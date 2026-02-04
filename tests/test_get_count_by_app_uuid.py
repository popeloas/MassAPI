import pytest
import testit
import grpc
from hamcrest import assert_that, equal_to, contains_string
from sqlalchemy import func

from config import APPLICATION_UUID
from helpers.base_helper import wait_expected_value_in_response
from helpers.error_texts import error_missing_identity_for_get_count_by_app_uuid_without_app
from helpers.models import CustomerApp
from tests import mass_client


class TestPositive:
    @pytest.mark.Smoke
    @testit.workItemIds(86302)
    @testit.displayName("Получение количества Mass приложения")
    @testit.externalId("Получение количества Mass приложения")
    def test_get_count_by_app_uuid(self, db_session, create_and_delete_mass_on_diff_apps):
        created_masses_on_base_app = 1
        with testit.step("Вызвать метод GetCountByAppUuid"):
            request_body = {
                "application_uuid": APPLICATION_UUID
            }
            get_response = wait_expected_value_in_response(
                mass_client.get_count_by_app, request_body,
                keys=['count'], expected_value=created_masses_on_base_app
            )
        with testit.step("Сравнить количество в ответе с количеством созданных ресурсов на переданном приложении"):
            assert_that(get_response.get("count"), equal_to(created_masses_on_base_app))

        with testit.step("Сравнить количество в ответе метода с фактическим кол-вом в бд"):
            db_response = (
                db_session.query(func.count(CustomerApp.id)).filter_by(application_uuid=APPLICATION_UUID).scalar()
            )
            assert_that(db_response, equal_to(get_response.get("count")))


class TestNegative:
    @pytest.mark.Regress
    @testit.workItemIds(86303)
    @testit.externalId('Получение информации по Mass (без обязательных параметров)')
    @testit.displayName('Получение информации по Mass (без обязательных параметров)')
    def test_get_count_by_app_uuid_without_required_fields(self):
        with testit.step('Вызвать метод GetCountByAppUuid'):
            body = {}
            response = mass_client.get_count_by_app(body=body, allow_failure=True)

        with testit.step('Проверяем ошибку'):
            assert_that(
                actual_or_assertion=response.details(),
                matcher=contains_string(error_missing_identity_for_get_count_by_app_uuid_without_app)
            )
            assert_that(
                actual_or_assertion=response.code(),
                matcher=equal_to(grpc.StatusCode.INVALID_ARGUMENT)
            )
