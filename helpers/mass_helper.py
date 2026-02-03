import random
import sys

import testit

from config import APPLICATION_UUID, CUSTOMER_ID
from helpers.base_helper import get_current_timestamp
from helpers.data_generation import generate_float, generate_int, generate_text
from helpers.enum_helper import FileType, ServiceType
from tests import mass_client


@testit.step("Вызвать метод Create для создания mass")
def create_mass(
        customer_id=CUSTOMER_ID,
        application_uuid=APPLICATION_UUID,
        mass_name='random',
        description='random',
        attributes=None,
):
    body = {
        "customer_id": customer_id if customer_id else None,
        "application_uuid": application_uuid,
        "mass_name": generate_text() if mass_name == 'random' else mass_name,
        "description": generate_text() if description == 'random' else description,
        "attributes": random_attributes() if attributes is True else attributes,
    }
    response = mass_client.create(body=body)
    return {"body": body, "response": response}


def update_mass(
        mass_id,
        application_uuid=APPLICATION_UUID,
        mass_name="random",
        description="random",
        attributes="random",
):
    body = {
        "mass_id": mass_id,
        "application_uuid": application_uuid,
        "mass_name": mass_name,
        "description": description,
        "attributes": random_attributes() if attributes == "random" else attributes,
    }
    response = mass_client.update(body=body)
    return {"body": body, "response": response}


@testit.step("Вызвать метод Delete для удаления mass")
def delete_mass(application_uuid, mass_ids: list):
    body = {"application_uuid": application_uuid, "mass_ids": mass_ids}
    response = mass_client.delete(body=body)
    return response


def get_list_by_filter(
        customer_id,
        application_uuid=None,
        mass_name=None,
        mass_id=None,
        date_from=None,
        date_to=None,
        limit=None,
        offset=None,
        file_type=None,
        order_by_size=None,
        order_by_duration=None,
        order_by_date_upload=None,
):
    body = {
        "customer_id": customer_id,
        "application_uuid": application_uuid,
        "mass_name": mass_name,
        "mass_id": mass_id,
        "date_from": date_from,
        "date_to": date_to,
        "limit": limit,
        "offset": offset,
        "file_type": file_type,
        "order_by_size": order_by_size,
        "order_by_duration": order_by_duration,
        "order_by_date_upload": order_by_date_upload,
    }
    response = mass_client.get_list_by_filter(body=body)
    return response


def get_max_numbers_type(number_type="int64"):
    max_types_number = {
        "int64": 9223372036854775807,
        "uint32": 4294967295,
        "uint64": 18446744073709551615,
        "float32": sys.float_info.max,
    }
    return max_types_number[number_type]


def random_attributes(exclude_keys=None, mass_file_type=None):
    exclude_keys = exclude_keys or []

    all_attributes = {
        "file_id": generate_int(),
        "size": generate_int(),
        "file_name": generate_text(),
        "extension": generate_text(),
        "path": generate_text(),
        "bucket": generate_text(),
        "file_type": mass_file_type if mass_file_type is not None else random.choice(list(FileType)).value,
        "service_type": random.choice(list(ServiceType)).value,
        "date_upload": get_current_timestamp(),
        "full_path": generate_text(),
        "duration": generate_int(),
        "text": generate_text(),
        "file_metadata_synthesis": {
            "lang": generate_text(),
            "voice": generate_text(),
            "emotion": generate_text(),
            "speed": generate_float(right_digits=0),
            "loudness_normalization": generate_int(),
            "metadata_text": generate_text(),
        }
    }
    return {k: v for k, v in all_attributes.items() if k not in exclude_keys}


default_attributes = {
    'file_type': 0,
    'service_type': 0
}


def attributes_to_delete(should_delete: bool) -> dict:
    attribute_keys = [
        "file_id", "size", "file_name", "extension", "path", "bucket",
        "file_type", "service_type", "date_upload", "full_path",
        "duration", "text", "file_metadata_synthesis"
    ]
    return {key: should_delete for key in attribute_keys}


def default_meta(count=1):
    return {
        'count': count,
        'limit': 0,
        'offset': 0,
        'next_offset': 0,
        'prev_offset': 0
    }


FAKE_CUSTOMER_ID = 78764376941
FAKE_MASS_ID = 67767676742
FAKE_MASS_NAME = "non_existing_name_12345"