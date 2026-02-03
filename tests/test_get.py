import pytest
import testit
import grpc
from hamcrest import assert_that, equal_to, contains_string

from config import CUSTOMER_ID, APPLICATION_UUID
from helpers.error_texts import error_missing_identity_for_get_by_id_without_app, \
    error_missing_identity_for_get_by_id_without_mass_id, error_mass_not_found, error_invalid_app_uuid
from helpers.mass_helper import create_mass, FAKE_MASS_ID
from tests import mass_client


class TestPositive:
    @pytest.mark.Regress
    @testit.workItemIds(84367, 86558)
    @testit.displayName("Получить информацию о mass по id")
    @testit.externalId("Получить информацию о mass по id")
    def test_get_mass_by_id(self, create_and_delete_mass):
        with testit.step("Вызвать метод Get для получения информации о Mass по id"):
            body = {
                "mass_id": create_and_delete_mass["response"]["mass_id"],
                "application_uuid": APPLICATION_UUID,
            }
            response = mass_client.get(body=body)

        with testit.step("Проверить, что в ответе данные о запрошенной Mass"):
            assert_that(
                actual_or_assertion=response["mass_id"],
                matcher=equal_to(create_and_delete_mass["response"]["mass_id"])
            )
            assert_that(
                actual_or_assertion=response["application_uuid"],
                matcher=equal_to(APPLICATION_UUID)
            )
            assert_that(
                actual_or_assertion=response["mass_name"],
                matcher=equal_to(create_and_delete_mass["body"]["mass_name"])
            )
            assert_that(
                actual_or_assertion=response["description"],
                matcher=equal_to(create_and_delete_mass["body"]["description"])
            )

    @pytest.mark.Regress
    @testit.workItemIds(86559)
    @testit.displayName("Получить информацию о mass по id с атрибутами")
    @testit.externalId("Получить информацию о mass по id с атрибутами")
    def test_get_mass_by_id_with_attributes(self, create_and_delete_mass_with_attr):
        with testit.step("Вызвать метод Get для получения информации о Mass с атрибутами по id"):
            body = {
                "mass_id": create_and_delete_mass_with_attr["response"]["mass_id"],
                "application_uuid": APPLICATION_UUID,
            }
            response = mass_client.get(body=body)

        with testit.step("Проверить, что в ответе данные о запрошенной Mass"):
            assert_that(
                actual_or_assertion=response["mass_id"],
                matcher=equal_to(create_and_delete_mass_with_attr["response"]["mass_id"])
            )
            assert_that(
                actual_or_assertion=response["application_uuid"],
                matcher=equal_to(APPLICATION_UUID)
            )
            assert_that(
                actual_or_assertion=response["mass_name"],
                matcher=equal_to(create_and_delete_mass_with_attr["body"]["mass_name"])
            )
            assert_that(
                actual_or_assertion=response["description"],
                matcher=equal_to(create_and_delete_mass_with_attr["body"]["description"])
            )
            assert_that(
                actual_or_assertion=response["attributes"],
                matcher=equal_to(create_and_delete_mass_with_attr["body"]["attributes"])
            )


class TestNegative:
    @pytest.mark.Regress
    @testit.workItemIds(87166)
    @testit.displayName("Получить информацию о mass по id (без обязательных параметров)")
    @testit.externalId("Получить информацию о mass по id (без обязательных параметров)")
    @pytest.mark.parametrize(
        "scenario, expected_error", [
            pytest.param("missing_application_uuid", error_missing_identity_for_get_by_id_without_app,
                         id="Без application_uuid"),
            pytest.param("missing_mass_id", error_missing_identity_for_get_by_id_without_mass_id, id="Без mass_id"),
        ]
    )
    def test_get_mass_without_required_params(self, scenario, expected_error, get_body_missing_required_fields):
        with testit.step('Вызвать метод Get с пропущенным обязательным полем'):
            response = mass_client.get(body=get_body_missing_required_fields, allow_failure=True)

        with testit.step('Проверить вывод ошибки'):
            assert_that(response.code(), equal_to(grpc.StatusCode.INVALID_ARGUMENT))
            assert_that(response.details(), contains_string(expected_error))

    @pytest.mark.Regress
    @testit.workItemIds(86566)
    @testit.displayName("Получить информацию о несуществующей mass")
    @testit.externalId("Получить информацию о несуществующей mass")
    def test_get_not_existing_mass(self, create_and_delete_mass):
        mass_id = create_and_delete_mass["response"]["mass_id"]
        with testit.step("Вызвать метод Get для несуществующей Mass"):
            body = {
                "mass_id": FAKE_MASS_ID,
                "application_uuid": APPLICATION_UUID,
            }
            response = mass_client.get(body=body, allow_failure=True)

        with testit.step("Проверить вывод ошибки"):
            assert_that(response.code(), equal_to(grpc.StatusCode.NOT_FOUND))
            assert_that(response.details(), equal_to(error_mass_not_found(APPLICATION_UUID, FAKE_MASS_ID)))

    @pytest.mark.Regress
    @testit.workItemIds(87170)
    @testit.displayName("Негативная валидация параметра 'application_uuid'")
    @testit.externalId("Негативная валидация параметра 'application_uuid'")
    @pytest.mark.parametrize(
        'value', [""]
    )
    def test_get_validate_application_uuid(self, value, create_and_delete_mass):
        request_body = {
            "mass_id": create_and_delete_mass["response"]["mass_id"],
            "application_uuid": value,
        }
        response = mass_client.get(body=request_body, allow_failure=True)
        with testit.step('Проверить ответ'):
            assert_that(response.code(), equal_to(grpc.StatusCode.INVALID_ARGUMENT))
            assert_that(response.details(), contains_string(error_invalid_app_uuid))