import grpc
from hamcrest import assert_that, equal_to, contains_string

from helpers.error_texts import error_customer_does_not_belong_to_app


def mass_name_already_exists(name):
    return f"Mass with name {name} already exists"


def assert_customer_does_not_belong_to_app(response, app, customer_id):
    assert_that(
        actual_or_assertion=response.details(),
        matcher=contains_string(error_customer_does_not_belong_to_app(app, customer_id))
    )
    assert_that(
        actual_or_assertion=response.code(),
        matcher=equal_to(grpc.StatusCode.INVALID_ARGUMENT)
    )