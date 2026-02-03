from hamcrest import assert_that, equal_to, none, not_none, greater_than, less_than, is_not


def assert_mass_table_attributes_fields(request_body, table_attributes):
    if "attributes" in request_body and request_body["attributes"] is not None:
        for attr_name, attr_field in {
            "file_id": "file_id",
            "size": "file_size",
            "file_name": "file_name",
            "extension": "file_extension",
            "path": "path",
            "bucket": "bucket",
            "file_type": "file_type",
            "service_type": "service_type",
            "date_upload": "date_upload",
            "full_path": "full_path",
            "duration": "duration",
            "text": "text"
        }.items():
            if attr_name in request_body["attributes"]:
                assert_that(
                    getattr(table_attributes, attr_field),
                    equal_to(request_body["attributes"][attr_name])
                )

        if "file_metadata_synthesis" in request_body["attributes"]:
            if request_body["attributes"]["file_metadata_synthesis"] is None:
                for field in [
                    "file_metadata_synthesis_lang",
                    "file_metadata_synthesis_voice",
                    "file_metadata_synthesis_emotion",
                    "file_metadata_synthesis_speed",
                    "file_metadata_synthesis_loudness_normalization",
                    "file_metadata_synthesis_metadata_text"
                ]:
                    assert_that(getattr(table_attributes, field), equal_to(None))
            else:
                for attr_name, attr_field in {
                    "lang": "file_metadata_synthesis_lang",
                    "voice": "file_metadata_synthesis_voice",
                    "emotion": "file_metadata_synthesis_emotion",
                    "speed": "file_metadata_synthesis_speed",
                    "loudness_normalization": "file_metadata_synthesis_loudness_normalization",
                    "metadata_text": "file_metadata_synthesis_metadata_text"
                }.items():
                    if attr_name in request_body["attributes"]["file_metadata_synthesis"]:
                        assert_that(
                            getattr(table_attributes, attr_field),
                            equal_to(request_body["attributes"]["file_metadata_synthesis"][attr_name])
                        )
    else:
        assert_that(table_attributes, none())


def assert_mass_table_list_fields(request_body, table_list, is_update=False):
    for attr_name, attr_field in {
        "description": "description",
        "mass_name": "mass_name"
    }.items():
        if attr_name in request_body and not is_update and attr_name != "mass_name":
            assert_that(
                getattr(table_list, attr_field),
                equal_to(request_body[attr_name])
            )
        elif attr_name in request_body and is_update:
            assert_that(
                getattr(table_list, attr_field),
                equal_to(request_body[attr_name])
            )