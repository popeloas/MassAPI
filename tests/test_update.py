import pytest
import testit
import grpc
import random

from hamcrest import assert_that, equal_to, contains_string, not_none

from config import APPLICATION_UUID
from helpers.base_helper import filter_out_keys, dict_ts_to_iso, timestamp_to_dict, get_current_timestamp
from helpers.data_generation import generate_text
from helpers.mass_helper import update_mass, FAKE_MASS_ID, random_attributes
from helpers.enum_helper import FileType, ServiceType
from helpers.error_texts import error_missing_identity_for_update_without_mass_id, \
    error_missing_identity_for_update_without_app, error_mass_not_found, error_invalid_app_uuid, \
    error_media_attributes_value_length
from helpers.models import List, Attributes, CustomerApp
from tests import mass_client


class TestPositive:
    @pytest.mark.Smoke
    @testit.workItemIds(106436, 84297)
    @testit.displayName('Изменение свойств Mass({step})')
    @testit.externalId('Изменение свойств Mass({step})')
    @pytest.mark.parametrize(
        'step, fixture_name',
        [
            pytest.param('создан без атрибутов', 'create_and_delete_mass', id="created without attr"),
            pytest.param('перезапись атрибутов', 'create_and_delete_mass_with_attr', id="rewriting attr")
        ],
    )
    def test_update_mass(self, db_session, request, step, fixture_name):
        mass_fixture = request.getfixturevalue(fixture_name)
        mass_id = mass_fixture.get("response").get("mass_id")

        with testit.step("Вызвать метод Update"):
            mass_body = update_mass(mass_id)['body']
            attributes = mass_body["attributes"]
            date_upload_dict = timestamp_to_dict(attributes["date_upload"])
            attributes['date_upload'] = dict_ts_to_iso(date_upload_dict)
            attributes['file_size'] = attributes['size']
            attributes['file_extension'] = attributes['extension']
            file_metadata_synthesis = attributes['file_metadata_synthesis']
            attributes = filter_out_keys(attributes, ['size', 'extension', 'file_metadata_synthesis'])

        with testit.step("Сделать запрос в БД для получения информации о mass"):
            table_list = db_session.query(List).filter_by(mass_id=mass_id).first()
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()

        with testit.step("Сравнить значения, отправленные на обновление, с данными в таблице list"):
            assert_that(table_list.mass_name, equal_to(mass_body['mass_name']))
            assert_that(table_list.description, equal_to(mass_body['description']))

        with testit.step("Сравнить значения, отправленные на обновление, с данными в таблице attributes"):
            for key, value in attributes.items():
                assert_that(getattr(table_attributes, key), equal_to(value), reason=key)
            for key, value in file_metadata_synthesis.items():
                assert_that(
                    getattr(table_attributes, f'file_metadata_synthesis_{key}'), equal_to(value), reason=key
                )

    @pytest.mark.Regress
    @testit.workItemIds(84478)
    @testit.displayName('Проверка ограничений параметра file_type')
    @testit.externalId('Проверка ограничений параметра file_type')
    @pytest.mark.parametrize(
        "file_type",
        [pytest.param(ft.value, id=ft.name) for ft in FileType]
    )
    def test_update_mass_all_file_types(self, db_session, create_and_delete_mass_with_attr, file_type):
        mass_id = create_and_delete_mass_with_attr.get("response").get("mass_id")
        with testit.step("Вызвать метод Update"):
            body = {
                "mass_id": mass_id,
                "application_uuid": APPLICATION_UUID,
                "mass_name": generate_text(),
                "description": generate_text(),
                "attributes": random_attributes(mass_file_type=file_type),
            }
            response = mass_client.update(body=body)

        with testit.step("Сделать запрос в БД для получения информации о mass"):
            table_list = db_session.query(List).filter_by(mass_id=mass_id).first()
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()

        with testit.step("Сравнить значения, отправленные на обновление, с данными в таблице"):
            assert_that(table_list.mass_name, equal_to(body['mass_name']))
            assert_that(table_list.description, equal_to(body['description']))
            assert_that(table_attributes.file_type, equal_to(file_type))

        with testit.step("Проверить ответ"):
            assert_that(response.get('mass_id'), equal_to(mass_id))
            assert_that(response.get('application_uuid'), equal_to(body['application_uuid']))
            assert_that(response.get('mass_name'), equal_to(body['mass_name']))
            assert_that(response.get('description'), equal_to(body['description']))

    @pytest.mark.Regress
    @testit.workItemIds(87162, 87163)
    @testit.displayName('Позитивная валидация параметров mass_name, description')
    @testit.externalId('Позитивная валидация параметров mass_name, description')
    @pytest.mark.parametrize(
        "param_name, db_name",
        [
            ("mass_name", "mass_name"), ("description", "description")
        ]
    )
    def test_update_mass_positive_validate(self, create_and_delete_mass, db_session, param_name, db_name):
        mass_id = create_and_delete_mass.get("response").get("mass_id")

        table_list_before = db_session.query(List).filter_by(mass_id=mass_id).first()
        value_from_create = getattr(table_list_before, db_name)

        with testit.step("Вызвать метод Update"):
            body = {"mass_id": mass_id, "application_uuid": APPLICATION_UUID, "mass_name": generate_text(),
                    "description": generate_text(), param_name: None}
            response = mass_client.update(body=body)

        with testit.step("Сделать запрос в БД для получения информации о mass"):
            table_list = db_session.query(List).filter_by(mass_id=mass_id).first()

        with testit.step("Сравнить значения, отправленные на обновление, с данными в таблице list"):
            assert_that(getattr(table_list, db_name), equal_to(value_from_create))

        with testit.step("Проверить ответ"):
            assert_that(response.get('mass_id'), equal_to(mass_id))
            assert_that(response.get('application_uuid'), equal_to(body['application_uuid']))

    @pytest.mark.Regress
    @testit.workItemIds(84762)
    @testit.displayName('Позитивная валидация параметров application_uuid')
    @testit.externalId('Позитивная валидация параметров application_uuid')
    def test_update_mass_positive_validate_app_uuid(self, create_and_delete_mass, db_session):
        mass_id = create_and_delete_mass.get("response").get("mass_id")

        table_list = db_session.query(List).filter_by(mass_id=mass_id).first()
        customer_app_id = table_list.customer_app_id
        table_customer_app = db_session.query(CustomerApp).filter_by(id=customer_app_id).first()
        value_from_create = getattr(table_customer_app, "application_uuid")

        with testit.step("Вызвать метод Update"):
            body = {"mass_id": mass_id, "application_uuid": None, "mass_name": generate_text(),
                    "description": generate_text()}
            response = mass_client.update(body=body)

        with testit.step("Сделать запрос в БД для получения информации о mass"):
            table_customer_app_updated = db_session.query(CustomerApp).filter_by(id=customer_app_id).first()

        with testit.step("Сравнить значения, отправленные на обновление, с данными в таблице list"):
            assert_that(getattr(table_customer_app_updated, "application_uuid"), equal_to(value_from_create))

        with testit.step("Проверить ответ"):
            assert_that(response.get('mass_id'), equal_to(mass_id))
            assert_that(response.get('application_uuid'), equal_to(value_from_create))

    @pytest.mark.Smoke
    @testit.workItemIds(84450)
    @testit.displayName('Изменение свойств Mass (ресурс не принадлежит app_uuid)')
    @testit.externalId('Изменение свойств Mass (ресурс не принадлежит app_uuid)')
    def test_update_mass_with_non_existing_id(self, db_session):
        mass_id = FAKE_MASS_ID

        with testit.step("Вызвать метод Update"):
            update_mass(mass_id)

        with testit.step("Проверить, что в таблице list нет записи"):
            table_list = db_session.query(List).filter_by(mass_id=mass_id).first()
            assert_that(table_list, equal_to(None))

        with testit.step("Проверить, что в таблице attributes нет записи"):
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()
            assert_that(table_attributes, equal_to(None))

    @pytest.mark.Regress
    @testit.workItemIds(86723, 87358, 87359, 87367, 87368, 87369, 87370, 87379, 87382, 87385, 87390)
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
            ("duration", 12345, "duration")
        ]
    )
    def test_update_mass_positive_validate_attributes(self, create_and_delete_mass, db_session, param_name,
                                                     param_value, db_name):
        mass_id = create_and_delete_mass.get("response").get("mass_id")
        with testit.step("Вызвать метод Update"):
            body = {
                "mass_id": mass_id,
                "application_uuid": APPLICATION_UUID,
                "mass_name": generate_text(),
                "description": generate_text(),
                "attributes": {
                    param_name: param_value
                }
            }
            response = mass_client.update(body=body)

        with testit.step("Проверить ответ"):
            assert_that(response.get('mass_id'), equal_to(mass_id))

        with testit.step("Проверить, что в таблице attributes"):
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()
            assert_that(
                getattr(table_attributes, db_name), equal_to(param_value)
            )

    @pytest.mark.Regress
    @testit.workItemIds(92096, 92097, 92098, 92099, 92100, 92101)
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
    def test_update_mass_positive_validate_attributes_file_metadata_synthesis(self, create_and_delete_mass,
                                                                              db_session, param_name,
                                                                              param_value, db_name):
        mass_id = create_and_delete_mass.get("response").get("mass_id")
        with testit.step("Вызвать метод Update"):
            body = {
                "mass_id": mass_id,
                "application_uuid": APPLICATION_UUID,
                "mass_name": generate_text(),
                "description": generate_text(),
                "attributes": {
                    "file_metadata_synthesis": {param_name: param_value}
                }
            }
            response = mass_client.update(body=body)

        with testit.step("Проверить ответ"):
            assert_that(response.get('mass_id'), equal_to(mass_id))

        with testit.step("Проверить, что в таблице attributes"):
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()
            assert_that(
                getattr(table_attributes, db_name), equal_to(param_value)
            )

    @pytest.mark.Regress
    @testit.workItemIds(87393)
    @testit.externalId('Позитивная валидация параметра attributes - date_upload')
    @testit.displayName('Позитивная валидация параметра attributes - date_upload')
    def test_update_mass_positive_validate_date_upload(self, create_and_delete_mass, db_session):
        mass_id = create_and_delete_mass.get("response").get("mass_id")
        timestamp = get_current_timestamp()
        
        with testit.step("Вызвать метод Update"):
            body = {
                "mass_id": mass_id,
                "application_uuid": APPLICATION_UUID,
                "mass_name": generate_text(),
                "description": generate_text(),
                "attributes": {
                    "date_upload": timestamp
                }
            }
            response = mass_client.update(body=body)
            
        with testit.step("Проверить ответ"):
            assert_that(response.get('mass_id'), equal_to(mass_id))
            
        with testit.step("Проверить, что в таблице attributes"):
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()
            # В БД сохраняется другое представление timestamp
            assert_that(table_attributes.date_upload, not_none())


class TestNegative:
    @pytest.mark.Regress
    @testit.workItemIds(87164, 87165)
    @testit.displayName("Обновление Mass (без обязательных параметров)")
    @testit.externalId("Обновление Mass (без обязательных параметров)")
    @pytest.mark.parametrize(
        "scenario, expected_error", [
            pytest.param("missing_application_uuid", error_missing_identity_for_update_without_app,
                         id="Без application_uuid"),
            pytest.param("missing_mass_id", error_missing_identity_for_update_without_mass_id, id="Без mass_id"),
        ]
    )
    def test_update_mass_without_required_params(self, scenario, expected_error, update_body_missing_required_fields):
        with testit.step('Вызвать метод Update с пропущенным обязательным полем'):
            response = mass_client.update(body=update_body_missing_required_fields, allow_failure=True)
            
        with testit.step('Проверить вывод ошибки'):
            assert_that(response.code(), equal_to(grpc.StatusCode.INVALID_ARGUMENT))
            assert_that(response.details(), contains_string(expected_error))
            
    @pytest.mark.Regress
    @testit.workItemIds(86565)
    @testit.displayName("Обновление несуществующей mass")
    @testit.externalId("Обновление несуществующей mass")
    def test_update_not_existing_mass(self, create_and_delete_mass):
        mass_id = FAKE_MASS_ID
        with testit.step("Вызвать метод Update для несуществующей Mass"):
            body = {
                "mass_id": mass_id,
                "application_uuid": APPLICATION_UUID,
                "mass_name": generate_text(),
                "description": generate_text(),
                "attributes": None,
            }
            response = mass_client.update(body=body, allow_failure=True)
            
        with testit.step("Проверить вывод ошибки"):
            assert_that(response.code(), equal_to(grpc.StatusCode.NOT_FOUND))
            assert_that(response.details(), equal_to(error_mass_not_found(APPLICATION_UUID, mass_id)))
            
    @pytest.mark.Regress
    @testit.workItemIds(87171)
    @testit.displayName("Негативная валидация параметра 'application_uuid'")
    @testit.externalId("Негативная валидация параметра 'application_uuid'")
    @pytest.mark.parametrize(
        'value', [""]
    )
    def test_update_validate_application_uuid(self, value, create_and_delete_mass):
        request_body = {
            "mass_id": create_and_delete_mass["response"]["mass_id"],
            "application_uuid": value,
            "mass_name": generate_text(),
            "description": generate_text(),
            "attributes": None,
        }
        response = mass_client.update(body=request_body, allow_failure=True)
        with testit.step('Проверить ответ'):
            assert_that(response.code(), equal_to(grpc.StatusCode.INVALID_ARGUMENT))
            assert_that(response.details(), contains_string(error_invalid_app_uuid))
