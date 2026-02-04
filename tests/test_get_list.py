import pytest
import testit
import grpc
from exolve_clients.helpers.base_helpers import ResponseWaiter
from grpc import StatusCode
from hamcrest import assert_that, equal_to, has_entries, contains_string
from helpers.error_texts import error_several_existing_ids

from config import APPLICATION_UUID, ANOTHER_APPLICATION_UUID
from helpers.error_asserts import mass_not_found_on_app
from helpers.mass_helper import default_attributes
from tests import mass_client


class TestPositive:
    @pytest.mark.count_masses(2)
    @pytest.mark.Smoke
    @testit.workItemIds(86297)
    @testit.displayName("Получение информации по нескольким Mass (ресурсы без свойств)")
    @testit.externalId("Получение информации по нескольким Mass (ресурсы без свойств)")
    def test_get_list(self, create_and_delete_mass):
        mass_create_list = [{**mass["body"], **mass["response"]} for mass in create_and_delete_mass]
        mass_ids = [mass['mass_id'] for mass in mass_create_list]

        with testit.step("Вызвать метод GetList"):
            request_body = {"application_uuid": APPLICATION_UUID, "mass_ids": mass_ids}
            waiter = ResponseWaiter(
                mass_client.get_list, request_body,
                keys=['mass'], expected_value=2
            )
            response = waiter.wait_for_value().get("mass")
            sorted_response = sorted(response, key=lambda x: x["mass_id"])

        with testit.step("Проверить, что в списке 2 mass"):
            assert_that(len(response), equal_to(2))

        with testit.step("Сравнить значения, отправленные на создание mass c полученным списком данных"):
            for idx, mass in enumerate(mass_create_list):
                assert_that(
                    sorted_response[idx],
                    has_entries(
                        application_uuid=mass["application_uuid"],
                        description=mass["description"],
                        customer_id=mass["customer_id"],
                        mass_name=mass["mass_name"],
                        mass_id=mass["mass_id"],
                        attributes=default_attributes,
                    ),
                )

    @pytest.mark.count_masses(2)
    @pytest.mark.Regress
    @testit.workItemIds(90619)
    @testit.displayName("Получение информации по нескольким Mass (у ресурсов есть свойства)")
    @testit.externalId("Получение информации по нескольким Mass (у ресурсов есть свойства)")
    def test_get_multiple_mass_with_attr(self, create_and_delete_masses_with_attr):
        mass_create_list = [{**mass["body"], **mass["response"]} for mass in create_and_delete_masses_with_attr]
        mass_ids = [mass['mass_id'] for mass in mass_create_list]

        with testit.step("Вызвать метод GetList"):
            request_body = {"application_uuid": APPLICATION_UUID, "mass_ids": mass_ids}
            waiter = ResponseWaiter(
                mass_client.get_list, request_body,
                keys=['mass'], expected_value=2
            )
            response = waiter.wait_for_value().get("mass")
            sorted_response = sorted(response, key=lambda x: x["mass_id"])

        with testit.step("Проверить, что в списке 2 mass"):
            assert_that(len(response), equal_to(2))

        with testit.step("Сравнить значения, отправленные на создание mass c полученным списком данных"):
            for idx, mass in enumerate(mass_create_list):
                expected_attrs = mass["attributes"]

                assert_that(
                    sorted_response[idx],
                    has_entries(
                        application_uuid=mass["application_uuid"],
                        description=mass["description"],
                        customer_id=mass["customer_id"],
                        mass_name=mass["mass_name"],
                        mass_id=mass["mass_id"],
                    ),
                )

                for key in [
                    "file_id", "file_name", "bucket", "size", "extension",
                    "path", "file_type", "service_type", "full_path",
                    "duration", "text"
                ]:
                    assert_that(
                        sorted_response[idx]["attributes"][key],
                        equal_to(expected_attrs[key]),
                        reason=f"Mismatch in attribute '{key}'"
                    )

                for subkey, value in expected_attrs["file_metadata_synthesis"].items():
                    assert_that(
                        sorted_response[idx]["attributes"]["file_metadata_synthesis"][subkey],
                        equal_to(value),
                        reason=f"Mismatch in file_metadata_synthesis['{subkey}']"
                    )

    @pytest.mark.count_masses(2)
    @pytest.mark.Regress
    @testit.workItemIds(97751)
    @testit.displayName("Получение списка mass по application_uuid ")
    @testit.externalId("Получение списка mass по application_uuid ")
    def test_get_list_with_app(self, create_and_delete_mass):
        mass_create_list = [{**mass["body"], **mass["response"]} for mass in create_and_delete_mass]

        with testit.step("Вызвать метод GetList"):
            request_body = {"application_uuid": APPLICATION_UUID}
            waiter = ResponseWaiter(
                mass_client.get_list, request_body,
                keys=['mass'], expected_value=2
            )
            response = waiter.wait_for_value().get("mass")
            sorted_response = sorted(response, key=lambda x: x["mass_id"])

        with testit.step("Проверить, что в списке 2 mass"):
            assert_that(len(response), equal_to(2))

        with testit.step("Сравнить значения, отправленные на создание mass c полученным списком данных"):
            for idx, mass in enumerate(mass_create_list):
                assert_that(
                    sorted_response[idx],
                    has_entries(
                        application_uuid=mass["application_uuid"],
                        description=mass["description"],
                        customer_id=mass["customer_id"],
                        mass_name=mass["mass_name"],
                        mass_id=mass["mass_id"],
                        attributes=default_attributes,
                    ),
                )


class TestNegative:
    @pytest.mark.Regress
    @testit.workItemIds(86298)
    @testit.displayName("Получение информации по нескольким Mass (id разных приложений)")
    @testit.externalId("Получение информации по нескольким Mass (id разных приложений)")
    def test_get_list_mass_ids_of_diff_apps(self, create_and_delete_mass_on_diff_apps):
        base_mass = create_and_delete_mass_on_diff_apps["base_app"]
        mass_id = base_mass["response"]["mass_id"]
        another_mass_id = create_and_delete_mass_on_diff_apps["another_app"]["response"]["mass_id"]

        with testit.step("Вызвать метод GetList с mass_id от разных приложений"):
            request_body = {
                "application_uuid": base_mass["body"]["application_uuid"],
                "mass_ids": [mass_id, another_mass_id],
            }
            waiter = ResponseWaiter(
                mass_client.get_list,
                request_body,
                expect_error=mass_not_found_on_app([another_mass_id], request_body['application_uuid'])
            )
            response = waiter.wait_for_value()

        with testit.step('Проверить вывод ошибки'):
            assert_that(response.code(), equal_to(StatusCode.NOT_FOUND))
            assert_that(
                response.details(),
                equal_to(mass_not_found_on_app([another_mass_id], request_body['application_uuid'])),
            )

    @pytest.mark.Regress
    @pytest.mark.count_masses(2)
    @pytest.mark.app_uuid(ANOTHER_APPLICATION_UUID)
    @testit.workItemIds(98500)
    @testit.displayName("Получение информации по нескольким Mass (mass_id не принадлежит приложению)")
    @testit.externalId("Получение информации по нескольким Mass (mass_id не принадлежит приложению)")
    def test_get_list_mass_does_not_belong_app(self, create_and_delete_mass):
        mass_ids = [mass['response']['mass_id'] for mass in create_and_delete_mass]

        with testit.step("Вызвать метод GetList с mass_ids от другого приложения"):
            request_body = {
                "application_uuid": APPLICATION_UUID,
                "mass_ids": mass_ids,
            }
            response = mass_client.get_list(body=request_body, allow_failure=True)

        with testit.step('Проверить вывод ошибки'):
            assert_that(response.code(), equal_to(StatusCode.NOT_FOUND))
            assert_that(
                response.details(),
                equal_to(mass_not_found_on_app(mass_ids, request_body['application_uuid']))
            )

    @pytest.mark.Regress
    @testit.workItemIds(93567)
    @testit.displayName("Получение информации по нескольким одинаковым mass_id ")
    @testit.externalId("Получение информации по нескольким одинаковым mass_id ")
    def test_get_list_with_duplicate_ids(self, create_and_delete_mass):
        mass = {**create_and_delete_mass["body"], **create_and_delete_mass["response"]}
        duplicate_ids = [mass["mass_id"], mass["mass_id"]]

        with testit.step("Вызвать метод GetList с дублирующимися mass_id"):
            request_body = {"application_uuid": APPLICATION_UUID, "mass_ids": duplicate_ids}

            response = mass_client.get_list(body=request_body, allow_failure=True)

        with testit.step('Проверяем ошибку'):
            assert_that(
                actual_or_assertion=response.details(),
                matcher=contains_string(error_several_existing_ids)
            )
            assert_that(
                actual_or_assertion=response.code(),
                matcher=equal_to(grpc.StatusCode.INVALID_ARGUMENT)
            )
