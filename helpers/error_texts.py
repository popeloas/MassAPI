error_missing_identity_for_create_without_app = 'rpc error: code = InvalidArgument desc = missing application_uuid in request'
error_missing_identity_for_create_without_customer_id = 'rpc error: code = InvalidArgument desc = missing customer_id in request'
error_missing_identity_for_create_without_mass_name = 'rpc error: code = InvalidArgument desc = missing mass_name in request'
error_missing_for_create_customer_id = 'missing customer_id in request'

error_missing_identity_for_update_without_mass_id = 'missing mass_id in request'
error_missing_identity_for_update_without_app = 'missing application_uuid in request'

error_missing_identity_for_delete_without_app = 'missing application_uuid in request'
error_missing_identity_for_delete_without_mass_ids = 'missing mass_ids in request'
error_no_mass_to_delete = 'there is no mass to delete'

error_missing_identity_for_get_by_id_without_app = 'missing application_uuid in request'
error_missing_identity_for_get_by_id_without_mass_id = 'missing mass_id in request'

error_missing_identity_for_get_without_customer_id = 'missing customer_id in request'

error_missing_identity_for_get_count_by_app_uuid_without_app = 'missing application_uuid in request'
error_missing_identity_for_get_count_by_customer_without_customer_id = 'missing customer_id in request'

error_missing_for_delete_attributes_mass_id = 'missing mass_id in request'
error_missing_for_delete_attributes_app = 'missing application_uuid in request'

error_invalid_app_uuid = 'invalid application_uuid in request'
error_invalid_mass_name = 'invalid mass_name in request'
error_invalid_mass_ids = 'invalid mass_ids in request'
error_invalid_metadata_text_length = "metadata_text length should be less than 4500 symbols"


def error_media_attributes_value_length(name, length, method):
    return f"{name} length should be less than {length} in {method}"


def error_media_ids_list_exceed_valid_length(limit):
    return f"field_error: mass_ids[N] max_size:{limit}"


def error_mass_not_found(app_id, mass_id):
    return f"Mass with id {mass_id} not found for application {app_id}"


def error_customer_does_not_belong_to_app(app_id, customer_id):
    return f"Application with uuid {app_id} doesn't belong to customer {customer_id}"