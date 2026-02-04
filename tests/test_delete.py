import pytest
import testit
from hamcrest import assert_that, equal_to, not_none

from config import ANOTHER_APPLICATION_UUID
from helpers.models import List, Attributes
from tests import mass_client


class TestPositive:
    @pytest.mark.Smoke
    @testit.workItemIds(84338)
    @testit.displayName('Удаление Mass {step}')
    @testit.externalId('Удаление Mass {step}')
    @pytest.mark.parametrize(
        'step, fixture_name',
        [
            pytest.param('без атрибутов', 'create_and_delete_mass', id="without attr"),
            pytest.param('с атрибутами', 'create_and_delete_mass_with_attr', id="with attr")
        ],
    )
    def test_delete_mass(self, db_session, request, fixture_name, step):
        mass = request.getfixturevalue(fixture_name)
        mass_id = mass.get('response').get('mass_id')

        with testit.step(f'Вызвать метод Delete, передав Mass {step}'):
            request_body = {
                "application_uuid": mass['body']['application_uuid'],
                "mass_ids": [mass_id]
            }
            mass_client.delete(body=request_body)

        with testit.step('Убедиться в удалении созданного Mass из таблицы list'):
            table_list = db_session.query(List).filter_by(mass_id=mass_id).first()
            assert_that(table_list, equal_to(None))

        with testit.step('Убедиться в удалении созданного Mass из таблицы attributes'):
            table_attributes = db_session.query(Attributes).filter_by(mass_id=mass_id).first()
            assert_that(table_attributes, equal_to(None))


class TestNegative:
    @pytest.mark.Regress
    @testit.workItemIds(84694)
    @testit.displayName('Удаление Mass (ресурс не принадлежит app_uuid)')
    @testit.externalId('Удаление Mass (ресурс не принадлежит app_uuid)')
    def test_delete_mass_another_app(self, db_session, create_and_delete_mass):
        mass_id = create_and_delete_mass.get('response').get('mass_id')

        with testit.step('Вызвать метод Delete c application_uuid не связанную с созданным Mass'):
            request_body = {
                "application_uuid": ANOTHER_APPLICATION_UUID,
                "mass_ids": [mass_id],
            }
            mass_client.delete(body=request_body)

        with testit.step('Убедиться, что mass не удалился из БД'):
            db_response = db_session.query(List).filter_by(mass_id=mass_id).first()
            assert_that(db_response, not_none())
