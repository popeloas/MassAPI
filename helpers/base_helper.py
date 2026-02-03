import time
from datetime import datetime, timezone
from typing import Type, List

from google.protobuf.descriptor import FieldDescriptor
from google.protobuf.message import Message
from google.protobuf.timestamp_pb2 import Timestamp
from grpc._channel import _InactiveRpcError
from protobuf_to_dict import protobuf_to_dict


def filter_out_keys(d: dict, keys_to_remove: list) -> dict:
    """
    Удаление из словаря ключ-значений по переданным ключам.

    Для тестов с большим количеством полей, где тело создания/обновления отличается от ответа в get.
    """
    if not isinstance(d, dict):
        return d

    return {
        key: (filter_out_keys(value, keys_to_remove) if isinstance(value, (dict, list)) else value)
        for key, value in d.items()
        if key not in keys_to_remove
    }


def get_nested_value(data: dict, keys: tuple):
    """
    Получает последнее вложенное значение из словаря по заданному пути ключей.

    :param data: Входной словарь.
    :param keys: Кортеж ключей, определяющий путь к искомому значению.
    :return: Значение по указанному пути или None, если путь недоступен.
    """
    try:
        for key in keys:
            data = data[key]
        return data
    except (KeyError, IndexError, TypeError):
        return None


def wait_expected_value_in_response(method, request_body, keys, expected_value, max_retries=20, delay=1):
    """
    Отправляет повторные запросы, пока не будет получен ожидаемый ответ или не исчерпается лимит попыток.

    :param method: Функция для выполнения запроса.
    :type method: Callable
    :param request_body: Тело запроса, передаваемое в метод.
    :param keys: Кортеж ключей для извлечения значения из ответа.
    :param expected_value: Ожидаемое значение, при получении которого запрос считается успешным.
    :param max_retries: Максимальное количество повторных попыток.
    :param delay: Время задержки между попытками в секундах.
    :return: Ответ метода, который либо соответствует ожидаемому значению, либо является последним полученным ответом.
    """
    last_response = None
    for _ in range(max_retries):
        last_response = method(request_body)

        if isinstance(last_response, _InactiveRpcError):
            time.sleep(delay)
            continue

        value = get_nested_value(last_response, keys)
        if value == expected_value:
            return last_response

        time.sleep(delay)

    return last_response


def get_current_timestamp():
    timestamp = Timestamp()
    timestamp.GetCurrentTime()
    return timestamp


def dict_ts_to_iso(ts_date: dict):
    seconds, nanos = ts_date["seconds"], ts_date["nanos"]
    dt = datetime.fromtimestamp(seconds + nanos / 1e9, tz=timezone.utc)
    dt_formatted = datetime.fromisoformat(dt.isoformat().replace("T", " "))
    return dt_formatted


def datetime_to_timestamp(date: datetime):
    timestamp = Timestamp()
    timestamp.FromDatetime(date)
    return timestamp


def timestamp_to_dict(ts: Timestamp):
    timestamp_dict = {"seconds": ts.seconds, "nanos": ts.nanos}
    return timestamp_dict


def fill_message_field(proto_obj: Message, value: dict):
    """Рекурсивно заполняет protobuf-сообщение из словаря."""
    for sub_key, sub_val in value.items():
        if sub_key not in proto_obj.DESCRIPTOR.fields_by_name:
            continue

        sub_field_desc = proto_obj.DESCRIPTOR.fields_by_name[sub_key]
        is_sub_message = sub_field_desc.message_type is not None
        is_sub_repeated = sub_field_desc.label == FieldDescriptor.LABEL_REPEATED

        if is_sub_repeated:
            field_list = getattr(proto_obj, sub_key)
            if not isinstance(sub_val, list):
                raise TypeError(f"Expected list for repeated field '{sub_key}'")
            if is_sub_message:
                for item in sub_val:
                    sub_msg = field_list.add()
                    if isinstance(item, dict):
                        fill_message_field(sub_msg, item)
                    elif isinstance(item, Message):
                        sub_msg.CopyFrom(item)
                    else:
                        raise TypeError(f"Unsupported item type in repeated message field '{sub_key}': {type(item)}")
            else:
                field_list.extend(sub_val)

        elif is_sub_message:
            sub_msg = getattr(proto_obj, sub_key)
            if isinstance(sub_val, dict):
                fill_message_field(sub_msg, sub_val)
            elif isinstance(sub_val, Message):
                sub_msg.CopyFrom(sub_val)
            else:
                raise TypeError(f"Unsupported type for nested field '{sub_key}': {type(sub_val)}")

        else:
            setattr(proto_obj, sub_key, sub_val)


def dicts_to_proto_dict(proto_cls: Type[Message], dicts: List[dict]) -> dict:
    """
    Создает словарь на основе protobuf-класса.

    Для облегчения сравнения ответа метода с тестовыми данными.
    Лишние поля от переданных словарей не используются.
    Если один и тот же ключ встречается с разными значениями — выбрасывается исключение.
    """
    if not isinstance(dicts, list) or not all(isinstance(d, dict) for d in dicts):
        raise ValueError("Expected a list of dictionaries as input")

    merged_dict = {}
    for d in dicts:
        for key, value in d.items():
            if key in merged_dict and merged_dict[key] != value:
                raise ValueError(f"Conflicting values for key '{key}': {merged_dict[key]} != {value}")
            merged_dict[key] = value

    proto_obj = proto_cls()
    fill_message_field(proto_obj, merged_dict)

    return protobuf_to_dict(proto_obj)
