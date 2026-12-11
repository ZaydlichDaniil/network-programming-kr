# Unit-тести для однієї функції - check_fields() з app/items.py
# Функція перевіряє тіло запиту POST/PUT і повертає текст помилки або None.

import pytest

from app.items import check_fields

GOOD_ITEM = {"title": "Ball", "price": 300, "size": "5", "weight": 0.4}


def test_good_item():
    assert check_fields(GOOD_ITEM) is None


def test_float_price_is_ok():
    item = dict(GOOD_ITEM, price=299.99)
    assert check_fields(item) is None


def test_zero_price_is_ok():
    item = dict(GOOD_ITEM, price=0)
    assert check_fields(item) is None


@pytest.mark.parametrize("body", [None, [], "text", 42])
def test_body_not_dict(body):
    assert check_fields(body) == "body must be a JSON object"


def test_missing_one_field():
    item = dict(GOOD_ITEM)
    del item["size"]
    assert check_fields(item) == "missing fields: size"


def test_missing_all_fields():
    assert check_fields({}) == "missing fields: title, price, size, weight"


@pytest.mark.parametrize("field, value", [
    ("price", -1),
    ("price", "100"),
    ("weight", -0.5),
    ("weight", None),
    ("price", True),
])
def test_bad_numbers(field, value):
    item = dict(GOOD_ITEM)
    item[field] = value
    assert check_fields(item) == f"'{field}' must be a non-negative number"


def test_partial_allows_missing_fields():
    # для PUT можна передати лише одне поле
    assert check_fields({"price": 100}, partial=True) is None


def test_partial_empty_body_is_ok():
    assert check_fields({}, partial=True) is None


def test_partial_still_checks_numbers():
    assert check_fields({"weight": -3}, partial=True) == "'weight' must be a non-negative number"
