import pytest
import testit
import grpc
from hamcrest import assert_that, equal_to, contains_string
from sqlalchemy import func

from config import CUSTOMER_ID
from helpers.base_helper import wait_expected_value_in_response
from helpers.models import CustomerApp
from helpers.error_texts import error_missing_identity_for_get_count_by_customer_without_customer_id
from tests import mass_client


class TestPositive:
    @pytest.mark.Smoke
    @testit.workItemIds(86306)
    @testit.displayName("Получение количества Mass клиента")
    @testit.externalId("Получение количества Mass клиента")
    def test_get_count_by_customer(self, db_session, create_and_delete_mass_on_diff_apps):
        created_masses = 2
        with testit.step("Вызвать метод GetCountByCustomer"):
            request_body = {
                "customer_id": CUSTOMER_ID
            }
            get_response = wait_expected_value_in_response(
                mass_client.get_count_by_customer, request_body,
                keys=['count'], expected_value=created_masses
            )
        with testit.step("Сравнить количество в ответе с количеством созданных ресурсов"):
            assert_that(get_response.get("count"), equal_to(created_masses))

        with testit.step("Сравнить количество в ответе метода с фактическим кол-вом в бд"):
            db_response = db_session.query(func.count(CustomerApp.id)).filter_by(customer_id=CUSTOMER_ID).scalar()
            assert_that(db_response, equal_to(get_response.get("count")))


class TestNegative:
    @pytest.mark.Regress
    @testit.workItemIds(86307)
    @testit.externalId('Получение количества Mass клиента (без обязательных параметров)')
    @testit.displayName('Получение количества Mass клиента (без обязательных параметров)')
    def test_get_count_by_customer_without_required_fields(self):
        with testit.step('Вызвать метод GetCountByCustomer'):
            body = {}
            response = mass_client.get_count_by_customer(body=body, allow_failure=True)

        with testit.step('Проверяем ошибку'):
            assert_that(
                actual_or_assertion=response.details(),
                matcher=contains_string(error_missing_identity_for_get_count_by_customer_without_customer_id)
            )
            assert_that(
                actual_or_assertion=response.code(),
                matcher=equal_to(grpc.StatusCode.INVALID_ARGUMENT)
            )
