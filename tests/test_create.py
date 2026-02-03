import pytest
import testit
import random
import grpc
from grpc import StatusCode
from hamcrest import assert_that, not_none, equal_to, contains_string, has_key

from config import CUSTOMER_ID, APPLICATION_UUID
from helpers.assertions import assert_mass_table_attributes_fields, assert_mass_table_list_fields
from helpers.base_helper import get_current_timestamp, timestamp_to_dict, dict_ts_to_iso
from helpers.data_generation import generate_text
from helpers.error_asserts import mass_name_already_exists, assert_customer_does_not_belong_to_app
from helpers.mass_helper import random_attributes, FAKE_CUSTOMER_ID
from helpers.error_texts import error_missing_identity_for_create_without_app, \
    error_missing_identity_for_create_without_customer_id, error_missing_identity_for_create_without_mass_name, \
    error_missing_for_create_customer_id, error_invalid_app_uuid, error_invalid_mass_name, \
    error_media_attributes_value_length, error_invalid_metadata_text_length
from helpers.models import Attributes, List, CustomerApp
from helpers.enum_helper import ServiceType
from tests import mass_client


class TestPositive:
    @pytest.mark.Regress
    @testit.workItemIds(84291, 86557)
    @testit.displayName('Создание Mass {step}')
    @testit.externalId('Создание Mass {step}')
    @pytest.mark.parametrize(
        'step, attr',
        [
            pytest.param('без атрибутов', None, id="without attr"),
            pytest.param('c атрибутами', random_attributes(), marks=pytest.mark.Smoke, id="with attr")
        ],
    )
    def test_create_mass(self, db_session, delete_masses_after_test, step, attr):
        with testit.step(f'Вызвать метод Create {step}'):
            request_body = {
                "customer_id": CUSTOMER_ID,
                "application_uuid": APPLICATION_UUID,
                "mass_name": generate_text(),
                "description": generate_text(),
                "attributes": attr,
            }
            mass = mass_client.create(body=request_body)
            mass_id = mass.get("mass_id")
            delete_masses_after_test(mass_id)

        with testit.step('Сделать запрос в БД для получения информации о Mass'):
            table_list = db_session.query(List).filter_by(mass_id=mass_id).first()
            customer_app_id = table_list.customer_app_id
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()
            table_customer_app = db_session.query(CustomerApp).filter_by(id=customer_app_id).first()

        with testit.step('Проверить, что запись создалась'):
            assert_that(table_list, not_none())

        with testit.step('Сравнить значения из запроса, с данными в БД'):
            assert_mass_table_list_fields(request_body, table_list)
            assert_mass_table_attributes_fields(request_body, table_attributes)
            assert_that(table_customer_app.customer_id, equal_to(request_body['customer_id']))
            assert_that(table_customer_app.application_uuid, equal_to(request_body['application_uuid']))

    @pytest.mark.Regress
    @testit.workItemIds(86722, 87115, 87122, 87116, 87117, 87120, 87118, 87125, 87119, 87207, 87121, 87123)
    @testit.externalId('Позитивная валидация параметров attributes')
    @testit.displayName('Позитивная валидация параметров attributes')
    @pytest.mark.parametrize(
        "param_name, param_value, db_name", [
            ("file_type", None, "file_type"),
            ("file_id", 12345, "file_id"),
            ("text", ";%", "text"),
            ("size", 12345, "file_size"),
            ("extension", "test", "file_extension"),
            ("full_path", "$%^", "full_path"),
            ("path", "test", "path"),
            ("service_type", random.choice(list(ServiceType)).value, "service_type"),
            ("service_type", None, "service_type"),
            ("bucket", "test", "bucket"),
            ("file_name", "test", "file_name"),
            ("duration", 12345, "duration"),
            ("date_upload", None, "date_upload")
        ]
    )
    def test_create_mass_positive_validate_attributes(self, delete_masses_after_test, db_session, param_name,
                                                      param_value, db_name):
        with testit.step("Вызвать метод Create"):
            body = {
                "customer_id": CUSTOMER_ID,
                "application_uuid": APPLICATION_UUID,
                "mass_name": generate_text(),
                "description": generate_text(),
                "attributes": {
                    param_name: param_value
                }
            }
            response = mass_client.create(body=body)
            mass_id = response.get("mass_id")
            delete_masses_after_test(mass_id)

        with testit.step("Проверить ответ"):
            assert_that(response, has_key("mass_id"))

        with testit.step("Проверить, что в таблице attributes"):
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()
            assert_that(
                getattr(table_attributes, db_name), equal_to(param_value)
            )

    @pytest.mark.Regress
    @testit.workItemIds(92043, 92088, 92089, 92091, 92092, 92093)
    @testit.externalId('Позитивная валидация параметров attributes - file_metadata_synthesis')
    @testit.displayName('Позитивная валидация параметров attributes - file_metadata_synthesis')
    @pytest.mark.parametrize(
        "param_name, param_value, db_name", [
            ("lang", None, "file_metadata_synthesis_lang"),
            ("lang", "test", "file_metadata_synthesis_lang"),
            ("voice", None, "file_metadata_synthesis_voice"),
            ("voice", "test", "file_metadata_synthesis_voice"),
            ("emotion", None, "file_metadata_synthesis_emotion"),
            ("emotion", "test", "file_metadata_synthesis_emotion"),
            ("speed", 5.5, "file_metadata_synthesis_speed"),
            ("speed", None, "file_metadata_synthesis_speed"),
            ("loudness_normalization", 10, "file_metadata_synthesis_loudness_normalization"),
            ("loudness_normalization", None, "file_metadata_synthesis_loudness_normalization"),
            ("metadata_text", "test", "file_metadata_synthesis_metadata_text"),
            ("metadata_text", None, "file_metadata_synthesis_metadata_text")
        ]
    )
    def test_create_mass_positive_validate_attributes_file_metadata_synthesis(self, delete_masses_after_test,
                                                                               db_session, param_name,
                                                                               param_value, db_name):
        with testit.step("Вызвать метод Create"):
            body = {
                "customer_id": CUSTOMER_ID,
                "application_uuid": APPLICATION_UUID,
                "mass_name": generate_text(),
                "description": generate_text(),
                "attributes": {
                    "file_metadata_synthesis": {param_name: param_value}
                }
            }
            response = mass_client.create(body=body)
            mass_id = response.get("mass_id")
            delete_masses_after_test(mass_id)

        with testit.step("Проверить ответ"):
            assert_that(response, has_key("mass_id"))

        with testit.step("Проверить, что в таблице attributes"):
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()
            assert_that(
                getattr(table_attributes, db_name), equal_to(param_value)
            )


class TestNegative:
    @pytest.mark.Regress
    @testit.workItemIds(84379)
    @testit.displayName('Создание Mass с одинаковым именем в том же приложении')
    @testit.externalId('Создание Mass с одинаковым именем в том же приложении')
    def test_create_with_same_name_same_app(self, create_and_delete_mass):
        """Проверка, что нельзя создать mass с тем же именем в том же приложении"""
        request_body = {
            "customer_id": CUSTOMER_ID,
            "application_uuid": APPLICATION_UUID,
            "mass_name": create_and_delete_mass["body"]["mass_name"],
            "description": generate_text(),
            "attributes": None,
        }
        with testit.step('Вызвать метод Create с существующим именем mass'):
            response = mass_client.create(body=request_body, allow_failure=True)

        with testit.step('Проверить вывод ошибки'):
            assert_that(response.code(), equal_to(StatusCode.ALREADY_EXISTS))
            assert_that(response.details(), equal_to(mass_name_already_exists(request_body['mass_name'])))

    @pytest.mark.Regress
    @testit.workItemIds(109644)
    @testit.displayName("Проверка уникальности application_uuid для Mass( приложение не принадлежит клиенту)")
    @testit.externalId("Проверка уникальности application_uuid для Mass( приложение не принадлежит клиенту)")
    def test_create_mass_app_does_not_belong_to_customer(self, create_and_delete_mass):
        with testit.step('Вызвать метод Create'):
            request_body = {
                "customer_id": FAKE_CUSTOMER_ID,
                "application_uuid": APPLICATION_UUID,
                "mass_name": create_and_delete_mass["body"]["mass_name"],
                "description": generate_text(),
                "attributes": None,
            }
        response = mass_client.create(body=request_body, allow_failure=True)

        with testit.step("Проверить вывод ошибки"):
            assert_customer_does_not_belong_to_app(response, APPLICATION_UUID, FAKE_CUSTOMER_ID)