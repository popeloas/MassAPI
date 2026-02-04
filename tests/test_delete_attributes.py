import pytest
import testit
import grpc
from hamcrest import assert_that, equal_to, contains_string
from sqlalchemy import select

from helpers.base_helper import filter_out_keys
from helpers.mass_helper import attributes_to_delete
from helpers.error_texts import error_missing_for_delete_attributes_mass_id
from helpers.models import Attributes
from tests import mass_client


class TestPositive:
    @pytest.mark.Smoke
    @testit.workItemIds(84326)
    @testit.displayName("Удаление свойств Mass (свойства заполнены)")
    @testit.externalId("Удаление свойств Mass (свойства заполнены)")
    def test_delete_attributes(self, db_session, create_and_delete_mass_with_attr):
        mass_id = create_and_delete_mass_with_attr["response"]["mass_id"]
        file_metadata_synthesis = create_and_delete_mass_with_attr['body']['attributes']['file_metadata_synthesis']

        with testit.step("Вызвать метод DeleteAttributes со всеми параметрами с True"):
            request_body = {
                "mass_id": mass_id,
                "attributes": attributes_to_delete(True)
            }
            mass_client.delete_attributes(body=request_body)
            attributes = request_body['attributes']
            attributes = filter_out_keys(attributes, ['file_metadata_synthesis'])
            attributes['file_size'] = attributes.pop('size')
            attributes['file_extension'] = attributes.pop('extension')

        with testit.step("Сделать запрос в БД"):
            table_attributes = (
                db_session.execute(select(Attributes).where(Attributes.mass_id == mass_id)).scalars().first()
            )
        with testit.step("Проверить удаление атрибутов"):
            for attr in attributes:
                assert_that(
                    getattr(table_attributes, attr), equal_to(None), reason=attr
                )
            for attr_key in file_metadata_synthesis:
                assert_that(
                    getattr(table_attributes, f'file_metadata_synthesis_{attr_key}'), equal_to(None), reason=attr_key
                )

    @pytest.mark.Regress
    @testit.workItemIds(87209)
    @testit.displayName("Удаление свойств Mass (свойства не заполнены)")
    @testit.externalId("Удаление свойств Mass (свойства не заполнены)")
    def test_delete_attributes_without_created_attr(self, db_session, create_and_delete_mass):
        mass_id = create_and_delete_mass["response"]["mass_id"]

        with testit.step("Вызвать метод DeleteAttributes со всеми параметрами с True"):
            request_body = {
                "mass_id": mass_id,
                "attributes": attributes_to_delete(True)
            }
            mass_client.delete_attributes(body=request_body)

        with testit.step("Сделать запрос в БД"):
            table_attributes = (
                db_session.execute(select(Attributes).where(Attributes.mass_id == mass_id)).scalars().first()
            )
        with testit.step("Проверить, что все поля (кроме mass_id) равны None"):
            column_names = [c.name for c in Attributes.__table__.columns]
            column_names.remove("mass_id")

            for name in column_names:
                value = getattr(table_attributes, name)
                assert_that(
                    value,
                    equal_to(None),
                    reason=name
                )

    @pytest.mark.Regress
    @testit.workItemIds(96944)
    @testit.displayName("Удаление атрибутов Mass (все параметры false)")
    @testit.externalId("Удаление атрибутов Mass (все параметры false)")
    def test_delete_attributes_all_params_false(self, db_session, create_and_delete_mass_with_attr):
        mass_id = create_and_delete_mass_with_attr["response"]["mass_id"]
        attributes = create_and_delete_mass_with_attr['body']['attributes']
        file_metadata_synthesis = attributes['file_metadata_synthesis']
        attributes = filter_out_keys(attributes, ['file_metadata_synthesis', 'date_upload'])
        attributes['file_size'] = attributes.pop('size')
        attributes['file_extension'] = attributes.pop('extension')

        with testit.step("Вызвать метод DeleteAttributes со всеми параметрами с False"):
            request_body = {
                "mass_id": mass_id,
                "attributes": attributes_to_delete(False)
            }
            mass_client.delete_attributes(body=request_body)

        with testit.step("Сделать запрос в БД"):
            table_attributes = (
                db_session.execute(select(Attributes).where(Attributes.mass_id == mass_id)).scalars().first()
            )
        with testit.step("Проверить, что атрибуты не изменились"):
            for key, value in attributes.items():
                assert_that(
                    getattr(table_attributes, key), equal_to(value), reason=key
                )
            for key, value in file_metadata_synthesis.items():
                assert_that(
                    getattr(table_attributes, f'file_metadata_synthesis_{key}'), equal_to(value), reason=key
                )

    @pytest.mark.Regress
    @testit.workItemIds(84570)
    @testit.displayName("Удаление атрибутов Mass без необязательных полей attributes")
    @testit.externalId("Удаление атрибутов Mass без необязательных полей attributes")
    def test_delete_attributes_without_attributes_field(self, db_session, create_and_delete_mass_with_attr):
        mass_id = create_and_delete_mass_with_attr["response"]["mass_id"]
        attributes = create_and_delete_mass_with_attr['body']['attributes']
        file_metadata_synthesis = attributes['file_metadata_synthesis']
        attributes = filter_out_keys(attributes, ['file_metadata_synthesis', 'date_upload'])
        attributes['file_size'] = attributes.pop('size')
        attributes['file_extension'] = attributes.pop('extension')

        with testit.step("Вызвать метод DeleteAttributes без attributes"):
            request_body = {
                "mass_id": mass_id
            }
            mass_client.delete_attributes(body=request_body)

        with testit.step("Сделать запрос в БД"):
            table_attributes = (
                db_session.execute(select(Attributes).where(Attributes.mass_id == mass_id)).scalars().first()
            )
        with testit.step("Проверить, что атрибуты не изменились"):
            for key, value in attributes.items():
                assert_that(
                    getattr(table_attributes, key), equal_to(value), reason=key
                )
            for key, value in file_metadata_synthesis.items():
                assert_that(
                    getattr(table_attributes, f'file_metadata_synthesis_{key}'), equal_to(value), reason=key
                )

    @pytest.mark.Regress
    @testit.workItemIds(87200, 87405, 87407, 87406, 87404, 87198, 87403, 87194, 87201,
                        87199, 87195, 87197, 92102)
    @testit.externalId('Позитивная валидация параметров attributes')
    @testit.displayName('Позитивная валидация параметров attributes')
    @pytest.mark.parametrize(
        "param_name, param_value, db_name", [
            ("file_type", None, "file_type"),
            ("file_type", True, "file_type"),
            ("file_id", None, "file_id"),
            ("file_id", True, "file_id"),
            ("size", None, "file_size"),
            ("size", True, "file_size"),
            ("file_name", None, "file_name"),
            ("file_name", True, "file_name"),
            ("text", None, "text"),
            ("text", True, "text"),
            ("date_upload", None, "date_upload"),
            ("date_upload", True, "date_upload"),
            ("extension", None, "file_extension"),
            ("extension", True, "file_extension"),
            ("full_path", None, "full_path"),
            ("full_path", True, "full_path"),
            ("path", None, "path"),
            ("path", True, "path"),
            ("service_type", None, "service_type"),
            ("service_type", True, "service_type"),
            ("bucket", None, "bucket"),
            ("bucket", True, "bucket"),
            ("duration", None, "duration"),
            ("duration", True, "duration")
        ]
    )
    def test_delete_attributes_positive_validate_attributes(self, create_and_delete_mass, db_session, param_name,
                                                           param_value, db_name):
        mass_id = create_and_delete_mass.get("response").get("mass_id")
        with testit.step("Вызвать метод DeleteAttributes"):
            body = {
                "mass_id": mass_id,
                "attributes": {
                    param_name: param_value
                }
            }
            response = mass_client.delete_attributes(body=body)

        with testit.step("Проверить ответ"):
            assert_that(response, equal_to({}))

        with testit.step("Проверить, что в таблице attributes"):
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()
            assert_that(
                getattr(table_attributes, db_name), equal_to(None)
            )

    @pytest.mark.Regress
    @testit.workItemIds(92102)
    @testit.externalId('Позитивная валидация параметров file_metadata_synthesis в attributes')
    @testit.displayName('Позитивная валидация параметров file_metadata_synthesis в attributes')
    @pytest.mark.parametrize(
        "value", [None, True]
    )
    def test_delete_attributes_positive_validate_file_metadata_synthesis(self, create_and_delete_mass, db_session,
                                                                        value):
        mass_id = create_and_delete_mass.get("response").get("mass_id")
        with testit.step("Вызвать метод DeleteAttributes"):
            body = {
                "mass_id": mass_id,
                "attributes": {
                    "file_metadata_synthesis": value
                }
            }
            response = mass_client.delete_attributes(body=body)

        with testit.step("Проверить ответ"):
            assert_that(response, equal_to({}))

        with testit.step("Проверить, что в таблице attributes"):
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()
            file_metadata_columns = ["file_metadata_synthesis_lang", "file_metadata_synthesis_voice",
                                    "file_metadata_synthesis_emotion", "file_metadata_synthesis_speed",
                                    "file_metadata_synthesis_loudness_normalization",
                                    "file_metadata_synthesis_metadata_text"]
            for column in file_metadata_columns:
                value = getattr(table_attributes, column)
                assert_that(value, equal_to(None), reason=column)


class TestNegative:
    @pytest.mark.Regress
    @testit.workItemIds(84560)
    @testit.externalId('Удаление атрибутов у Mass (без обязательных параметров)')
    @testit.displayName('Удаление атрибутов у Mass (без обязательных параметров)')
    def test_delete_attributes_without_required_fields(self):
        with testit.step('Вызвать метод DeleteAttributes'):
            body = {}
            response = mass_client.delete_attributes(body=body, allow_failure=True)

        with testit.step('Проверяем ошибку'):
            assert_that(
                actual_or_assertion=response.details(),
                matcher=contains_string(error_missing_for_delete_attributes_mass_id)
            )
            assert_that(
                actual_or_assertion=response.code(),
                matcher=equal_to(grpc.StatusCode.INVALID_ARGUMENT)
            )

    @pytest.mark.Regress
    @testit.workItemIds(87184)
    @testit.externalId('Негативная валидация параметра mass_id')
    @testit.displayName('Негативная валидация параметра mass_id')
    @pytest.mark.parametrize(
        "value", [None, 9223372036854775808]
    )
    def test_delete_attributes_negative_validate_mass_id(self, value):
        with testit.step('Вызвать метод DeleteAttributes'):
            body = {
                "mass_id": value
            }
            response = mass_client.delete_attributes(body=body, allow_failure=True)

        with testit.step('Проверяем ошибку'):
            assert_that(
                actual_or_assertion=response.details(),
                matcher=contains_string(error_missing_for_delete_attributes_mass_id)
            )
            assert_that(
                actual_or_assertion=response.code(),
                matcher=equal_to(grpc.StatusCode.INVALID_ARGUMENT)
            )
