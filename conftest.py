import pytest

from config import ANOTHER_APPLICATION_UUID, APPLICATION_UUID, CUSTOMER_ID
from helpers.db import Session
from helpers.mass_helper import create_mass, delete_mass, get_list_by_filter

pytest_plugins = ["conftest_settings"]


@pytest.fixture
def db_session():
    session = Session()
    yield session
    session.close()


@pytest.fixture(scope="session", autouse=True)
def delete_masses_before_session():
    masses = get_list_by_filter(customer_id=CUSTOMER_ID).get("masses", [])
    if masses:
        result = {}
        for mass in masses:
            result.setdefault(mass["application_uuid"], []).append(mass["mass_id"])
        for application, mass_ids in result.items():
            delete_mass(application, mass_ids)


@pytest.fixture
def create_and_delete_mass(request):
    count_mass = (
        request.node.get_closest_marker("count_masses").args[0]
        if request.node.get_closest_marker("count_masses")
        else 1
    )
    app_uuid = (
        request.node.get_closest_marker("app_uuid").args[0]
        if request.node.get_closest_marker("app_uuid")
        else APPLICATION_UUID
    )
    mass_list = [create_mass(customer_id=CUSTOMER_ID, application_uuid=app_uuid) for _ in range(count_mass)]

    yield mass_list if count_mass > 1 else mass_list[0]
    for mass in mass_list:
        delete_mass(mass['body']['application_uuid'], [mass['response']['mass_id']])


@pytest.fixture
def create_and_delete_mass_with_attr():
    mass = create_mass(customer_id=CUSTOMER_ID, application_uuid=APPLICATION_UUID, attributes=True)
    yield mass
    delete_mass(mass['body']['application_uuid'], [mass['response']['mass_id']])


@pytest.fixture
def create_and_delete_masses_with_attr():
    masses = []
    for _ in range(2):
        mass = create_mass(
            customer_id=CUSTOMER_ID,
            application_uuid=APPLICATION_UUID,
            attributes=True
        )
        masses.append(mass)

    yield masses

    for mass in masses:
        delete_mass(
            mass['body']['application_uuid'],
            [mass['response']['mass_id']]
        )


@pytest.fixture
def create_and_delete_mass_on_diff_apps():
    mass_list = [
        create_mass(customer_id=CUSTOMER_ID, application_uuid=app)
        for app in [APPLICATION_UUID, ANOTHER_APPLICATION_UUID]
    ]
    yield {"base_app": mass_list[0], "another_app": mass_list[1]}
    for mass in mass_list:
        delete_mass(mass["body"]["application_uuid"], [mass["response"]["mass_id"]])


@pytest.fixture
def delete_masses_after_test():
    masses_to_delete = []

    def _mass_to_delete(del_mass_id):
        masses_to_delete.append(del_mass_id)
        return del_mass_id

    yield _mass_to_delete
    delete_mass(APPLICATION_UUID, masses_to_delete)


@pytest.fixture
def update_body_missing_required_fields(scenario, create_and_delete_mass):
    if scenario == "missing_application_uuid":
        return {
            "customer_id": create_and_delete_mass['body']['customer_id'],
            "mass_name": create_and_delete_mass['body']['mass_name'],
        }
    elif scenario == "missing_customer_id":
        return {
            "application_uuid": create_and_delete_mass['body']['application_uuid'],
            "mass_name": create_and_delete_mass['body']['mass_name'],
        }
    elif scenario == "missing_mass_name":
        return {
            "application_uuid": create_and_delete_mass['body']['application_uuid'],
            "customer_id": create_and_delete_mass['body']['customer_id'],
        }


@pytest.fixture
def get_body_missing_required_fields(scenario, create_and_delete_mass):
    if scenario == "missing_application_uuid":
        return {
            "mass_id": create_and_delete_mass['response']['mass_id'],
        }
    elif scenario == "missing_mass_id":
        return {
            "application_uuid": create_and_delete_mass['body']['application_uuid'],
        }


@pytest.fixture
def empty_meta():
    return {"count": 0, "limit": 0, "offset": 0, "next_offset": 0, "prev_offset": 0}