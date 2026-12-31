"""How the finite field (field.Field) must behave."""

import pytest

from sonar_sequences.field import get_field


def test_101_field_tables_are_inverse():
    field = get_field(3, 4)
    assert field.log(field.power(range(field.order))).tolist() == list(range(80))
    assert field.log([0, 0, 0, 0]) == field.LOG_ZERO


def test_102_field_tables_are_read_only():
    with pytest.raises(ValueError):
        get_field(3, 4).power(3)[0] = 2
