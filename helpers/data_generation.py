from faker import Faker

faker = Faker()


def generate_text(min_chars=5, max_chars=10) -> str:
    return faker.pystr(min_chars=min_chars, max_chars=max_chars)


def generate_float(min_value=0, max_value=999, positive=False, right_digits=1) -> float:
    return faker.pyfloat(
        min_value=min_value,
        max_value=max_value,
        positive=positive,
        right_digits=right_digits,
    )


def generate_int(min_value=1111, max_value=99999) -> int:
    return faker.pyint(min_value=min_value, max_value=max_value)
