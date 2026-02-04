import pytest
import testit
import grpc
from exolve_clients.helpers.base_helpers import ResponseWaiter, filter_out_keys
from hamcrest import (assert_that, equal_to, has_entries, contains_inanyorder, empty,
                     less_than_or_equal_to, contains_string)
from mtt.oliwio.resource.mass.mass_api.v2.mass_types_pb2 import MassElement
from helpers.error_texts import (error_missing_identity_for_get_without_customer_id,
                                 error_invalid_app_uuid,
                                 error_invalid_mass_name,
                                 error_missing_identity_for_get_by_id_without_mass_id)
from config import CUSTOMER_ID, APPLICATION_UUID, ANOTHER_APPLICATION_UUID
from helpers.base_helper import dicts_to_proto_dict
from helpers.mass_helper import default_meta, FAKE_MASS_NAME
from tests import mass_client


class TestPositive:
    @pytest.mark.Smoke
    @testit.workItemIds(86310)
    @testit.displayName("Получение списка Mass (заполнены все фильтры)")
    @testit.externalId("Получение списка Mass (заполнены все фильтры)")
    def test_get_list_by_all_filter(
            self, db_session, create_and_delete_mass_with_attr, create_and_delete_mass_on_diff_apps
    ):
        mass_id = create_and_delete_mass_with_attr['response']['mass_id']
        created_mass = create_and_delete_mass_with_attr['body']
        created_mass.update({'mass_id': mass_id})
        attributes = create_and_delete_mass_with_attr['body']['attributes']
        created_mass.pop('attributes')
        created_mass.update(attributes)
        created_mass = dicts_to_proto_dict(MassElement, [created_mass])

        with testit.step("Вызвать метод GetListByFilter"):
            request_body = {
                "customer_id": CUSTOMER_ID,
                "application_uuid": APPLICATION_UUID,
                "mass_name": created_mass['mass_name'],
                "mass_id": mass_id,
                "file_type": created_mass['file_type'],
            }
            waiter = ResponseWaiter(
                mass_client.get_list_by_filter, request_body,
                keys=['masses'], expected_value=1
            )
            response = waiter.wait_for_value()

        with testit.step("Проверить, что в ответе необходимый Mass"):
            assert_that(response['masses'][0], has_entries(created_mass))
            assert_that(response['meta'], equal_to(default_meta()))

    @pytest.mark.Regress
    @testit.workItemIds(111253)
    @testit.displayName('Получение списка Mass (проверка пагинации)')
    @testit.externalId('Получение списка Mass (проверка пагинации)')
    @pytest.mark.count_masses(6)
    def test_get_list_by_filter_pagination_check(self, create_and_delete_mass):
        created_mass_ids = [e['response']['mass_id'] for e in create_and_delete_mass]

        with testit.step('Вызвать метод GetListByFilter с фильтрами пагинации'):
            limit, offset = 2, 3

            body = {
                'customer_id': CUSTOMER_ID,
                'application_uuid': APPLICATION_UUID,
                'limit': limit,
                'offset': offset,
            }
            waiter = ResponseWaiter(
                mass_client.get_list_by_filter, body,
                keys=['meta', 'count'], expected_value=6
            )
            get_response = waiter.wait_for_value()

        with testit.step('Проверить возвращенные masses'):
            get_mass_ids = [e['mass_id'] for e in get_response['masses']]

            assert_that(len(get_response['masses']), equal_to(limit))
            assert_that(created_mass_ids[offset - 1:offset + limit], get_mass_ids)
            assert_that(
                get_response['meta'],
                equal_to(
                    {
                        'count': 6,
                        'limit': limit,
                        'offset': offset,
                        'next_offset': 5,
                        'prev_offset': 1,
                    },
                ),
            )

    @pytest.mark.Regress
    @testit.workItemIds(86311, 86312)
    @testit.displayName("Получение списка Mass по {param_name}")
    @testit.externalId("Получение списка Mass по {param_name}")
    @pytest.mark.parametrize(
        "param_name, application_uuid, count, check_response",
        [('customer_id', None, 2, lambda response, mass: (
                assert_that(response['masses'], contains_inanyorder(*[has_entries(m) for m in mass])))),
         ('application_uuid', APPLICATION_UUID, 1, lambda response, mass: (
                 assert_that(response['masses'][0], has_entries(mass[0])))
          )],
        ids=["without application_uuid", "with application_uuid"]
    )
    def test_get_list_by_filter_customer_or_app(
            self, db_session, create_and_delete_mass_on_diff_apps, param_name, application_uuid, count, check_response
    ):
        created_mass = [{**item['body'], **item['response']} for item in create_and_delete_mass_on_diff_apps.values()]
        created_mass = filter_out_keys(created_mass, ['attributes'])

        with testit.step(f"Вызвать метод GetListByFilter с {param_name}"):
            request_body = {
                "customer_id": CUSTOMER_ID,
                "application_uuid": application_uuid,
            }
            waiter = ResponseWaiter(
                mass_client.get_list_by_filter, request_body,
                keys=['masses'], expected_value=count
            )
            response = waiter.wait_for_value()

        with testit.step("Проверить ответ"):
            check_response(response, created_mass)
            assert_that(response['meta'], equal_to(default_meta(count=count)))

    @pytest.mark.Regress
    @testit.workItemIds(86313)
    @testit.displayName("Получение списка Mass по mass_name")
    @testit.externalId("Получение списка Mass по mass_name")
    def test_get_list_by_customer_and_name(
            self, db_session, create_and_delete_mass_with_attr, create_and_delete_mass_on_diff_apps
    ):
        mass_id = create_and_delete_mass_with_attr['response']['mass_id']
        created_mass = create_and_delete_mass_with_attr['body']
        created_mass.update({'mass_id': mass_id})
        attributes = created_mass.pop('attributes')
        created_mass.update(attributes)
        created_mass = dicts_to_proto_dict(MassElement, [created_mass])

        with testit.step("Вызвать метод GetListByFilter только по customer_id и mass_name"):
            request_body = {
                "customer_id": CUSTOMER_ID,
                "mass_name": created_mass['mass_name'],
            }
            waiter = ResponseWaiter(
                mass_client.get_list_by_filter, request_body,
                keys=['masses'], expected_value=1
            )
            response = waiter.wait_for_value()

        with testit.step("Проверить, что в ответе найден нужный Mass"):
            assert_that(response['masses'][0], has_entries(created_mass))
            assert_that(response['meta'], equal_to(default_meta()))

    @pytest.mark.Regress
    @testit.workItemIds(111289)
    @testit.displayName("Получение списка Mass (проверка параметра file_type)")
    @testit.externalId("Получение списка Mass (проверка параметра file_type)")
    def test_get_list_by_customer_and_file_type(
            self, db_session, create_and_delete_mass_with_attr, create_and_delete_mass_on_diff_apps
    ):
        mass_id = create_and_delete_mass_with_attr['response']['mass_id']
        created_mass = create_and_delete_mass_with_attr['body']
        created_mass.update({'mass_id': mass_id})
        attributes = created_mass.pop('attributes')
        created_mass.update(attributes)
        created_mass = dicts_to_proto_dict(MassElement, [created_mass])

        with testit.step("Вызвать метод GetListByFilter только по customer_id и mass_name"):
            request_body = {
                "customer_id": CUSTOMER_ID,
                "application_uuid": APPLICATION_UUID,
                "file_type": created_mass['file_type'],
            }
            waiter = ResponseWaiter(
                mass_client.get_list_by_filter, request_body,
                keys=['masses'], expected_value=1
            )
            response = waiter.wait_for_value()

        with testit.step("Проверить, что в ответе найден нужный Mass"):
            assert_that(response['masses'][0], has_entries(created_mass))
            assert_that(response['meta'], equal_to(default_meta()))

    @pytest.mark.Regress
    @testit.workItemIds(94080)
    @testit.displayName("Получение списка Mass по mass_id")
    @testit.externalId("Получение списка Mass по mass_id")
    def test_get_list_by_customer_and_mass_id(
            self, db_session, create_and_delete_mass_with_attr, create_and_delete_mass_on_diff_apps
    ):
        mass_id = create_and_delete_mass_with_attr['response']['mass_id']
        created_mass = create_and_delete_mass_with_attr['body']
        created_mass.update({'mass_id': mass_id})
        attributes = created_mass.pop('attributes')
        created_mass.update(attributes)
        created_mass = dicts_to_proto_dict(MassElement, [created_mass])

        with testit.step("Вызвать метод GetListByFilter только по customer_id и mass_name"):
            request_body = {
                "customer_id": CUSTOMER_ID,
                "mass_id": mass_id,
            }
            waiter = ResponseWaiter(
                mass_client.get_list_by_filter, request_body,
                keys=['masses'], expected_value=1
            )
            response = waiter.wait_for_value()

        with testit.step("Проверить, что в ответе найден нужный Mass"):
            assert_that(response['masses'][0], has_entries(created_mass))
            assert_that(response['meta'], equal_to(default_meta()))

    @pytest.mark.Smoke
    @testit.workItemIds(86314)
    @testit.displayName("Получение списка Mass (фильтры не соответствуют ресурсу)")
    @testit.externalId("Получение списка Mass (фильтры не соответствуют ресурсу)")
    @pytest.mark.parametrize(
        "filter_field, filter_value",
        [
            ("application_uuid", ANOTHER_APPLICATION_UUID),
            ("mass_name", FAKE_MASS_NAME),
        ]
    )
    def test_get_list_with_invalid_filters(
            self, db_session, create_and_delete_mass_with_attr,
            filter_field, filter_value, empty_meta):
        with testit.step(f"Вызвать метод GetListByFilter с некорректным {filter_field}"):
            request_body = {
                "customer_id": CUSTOMER_ID,
                filter_field: filter_value,
            }
            waiter = ResponseWaiter(
                mass_client.get_list_by_filter, request_body,
                keys=['masses'], expected_value=0
            )
            response = waiter.wait_for_value()

        with testit.step("Проверить, что ответ пустой"):
            assert_that(response['masses'], empty())
            assert_that(response['meta'], equal_to(empty_meta))

    @pytest.mark.count_masses(5)
    @pytest.mark.Regress
    @testit.workItemIds(91102, 91103)
    @testit.displayName('Проверка параметра limit и offset функции GetListByFilter')
    @testit.externalId('Проверка параметра limit и offset функции GetListByFilter')
    @pytest.mark.parametrize(
        'limit, offset',
        [
            (2, 0), (3, 0), (1, 1), (2, 1), (1, 2), (3, 1), (0, 0), (1, 0)
        ]
    )
    def test_get_list_filters_limit_offset_check(self, create_and_delete_mass, limit, offset):
        mass_ids = [entry["response"]["mass_id"] for entry in create_and_delete_mass]

        with testit.step(f'Вызвать метод GetListByFilter с limit={limit}, offset={offset}'):
            body = {
                "customer_id": CUSTOMER_ID,
                "limit": limit,
                "offset": offset
            }
            resp = mass_client.get_list_by_filter(body)
            response = resp.get("masses", [])
            meta = resp.get("meta", {})

        with testit.step("Проверить meta.limit и meta.offset"):
            assert_that(meta.get("limit"), equal_to(limit))
            assert_that(meta.get("offset"), equal_to(offset))

        with testit.step("Фильтровать только созданные в тесте Masses"):
            filtered_masses = [s for s in response if s["mass_id"] in mass_ids]

        with testit.step('Проверить количество возвращённых записей'):
            assert_that(len(filtered_masses), less_than_or_equal_to(limit))


class TestNegative:
    @pytest.mark.Regress
    @testit.workItemIds(86316)
    @testit.displayName("Получение списка Mass (пустое тело запроса)")
    @testit.externalId("Получение списка Mass (пустое тело запроса)")
    def test_get_list_by_filter_with_empty_boby(self):
        with testit.step('Вызвать метод GetListByFilter'):
            request_body = {}
        response = mass_client.get_list_by_filter(body=request_body, allow_failure=True)

        with testit.step('Проверяем ошибку'):
            assert_that(
                actual_or_assertion=response.details(),
                matcher=contains_string(error_missing_identity_for_get_without_customer_id)
            )
            assert_that(
                actual_or_assertion=response.code(),
                matcher=equal_to(grpc.StatusCode.INVALID_ARGUMENT)
            )

    @pytest.mark.Regress
    @testit.workItemIds(87411, 87410, 87415, 94081)
    @testit.displayName("Негативная валидация обязательных параметров фильтра")
    @testit.externalId("Негативная валидация обязательных параметров фильтра")
    @pytest.mark.parametrize(
        "param_name, param_value, expected_error",
        [
            ("customer_id", None, error_missing_identity_for_get_without_customer_id),
            ("customer_id", 9223372036854775808, error_missing_identity_for_get_without_customer_id),
            ("application_uuid", "", error_invalid_app_uuid),
            ("mass_name", "", error_invalid_mass_name),
            ("mass_name", "a" * 129, error_invalid_mass_name),
            ("mass_id", 0, error_missing_identity_for_get_by_id_without_mass_id),
            ("mass_id", 9223372036854775808, error_missing_identity_for_get_by_id_without_mass_id),
        ]
    )
    def test_get_list_by_filter_negative_validation(self, param_name, param_value, expected_error):
        request_body = {
            "customer_id": CUSTOMER_ID,
            param_name: param_value
        }

        response = mass_client.get_list_by_filter(body=request_body, allow_failure=True)

        with testit.step(f"Проверить ответ для {param_name}={param_value}"):
            assert_that(
                actual_or_assertion=response.details(),
                matcher=contains_string(expected_error)
            )
            assert_that(
                actual_or_assertion=response.code(),
                matcher=equal_to(grpc.StatusCode.INVALID_ARGUMENT)
            )
