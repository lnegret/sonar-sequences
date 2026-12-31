"""General results, checked over many fields and primitive elements."""

import pytest

from sonar_sequences import (
    alpha_exponents,
    beta_exponents,
    bose,
    is_sonar,
    shift,
    shift_to_bose,
    stb_parameters,
)
from sonar_sequences.field import get_field

FIELDS = [(2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (5, 1), (7, 1), (11, 1), (13, 1), (5, 2)]


@pytest.mark.parametrize("p, r", FIELDS)
def test_shift_bose_and_stb(p, r):
    q = p**r
    for m in alpha_exponents(p, r)[:12].tolist():
        b = bose(p, r, m)
        assert len(b) == q and b.min() >= 1 and b.max() <= q - 1
        assert is_sonar(b, q - 1)
        for w in beta_exponents(p, r)[:4].tolist():
            s = shift(p, r, m, w)
            assert len(s) == q and s.min() >= 1 and s.max() <= q - 1
            assert is_sonar(s, q - 1)
            lam, mu = stb_parameters(p, r, m, w)
            assert shift_to_bose(s, lam, mu).tolist() == b.tolist()


@pytest.mark.parametrize("p, r", [(5, 1), (2, 3), (3, 2)])
def test_exponents_can_be_used_directly(p, r):
    """Values taken from the exponent arrays are NumPy integers."""
    m, w = alpha_exponents(p, r)[1], beta_exponents(p, r)[-1]
    s = shift(p, r, m, w)
    assert s.tolist() == shift(p, r, int(m), int(w)).tolist()
    lam, mu = stb_parameters(p, r, m, w)
    assert type(lam) is int and type(mu) is int
    assert shift_to_bose(s, lam, mu).tolist() == bose(p, r, m).tolist()


@pytest.mark.parametrize("turns", [-1, 1, 3 * 10**17, 10**30])
def test_exponents_are_periodic(turns):
    m, w = 7 + 24 * turns, 6 + 24 * turns
    assert shift(5, 1, m, w).tolist() == shift(5, 1, 7, 6).tolist()
    assert bose(5, 1, m).tolist() == bose(5, 1, 7).tolist()
    assert stb_parameters(5, 1, m, w) == stb_parameters(5, 1, 7, 6)


def test_smallest_field():
    """For q = 2 the modulus is 1, so the only possible sequence is [1, 1]."""
    assert alpha_exponents(2, 1).tolist() == [1, 2]
    assert beta_exponents(2, 1).tolist() == [3]
    for m in (1, 2):
        s, b = shift(2, 1, m, 3), bose(2, 1, m)
        assert s.tolist() == b.tolist() == [1, 1]
        assert is_sonar(s, 1)
        assert shift_to_bose(s, *stb_parameters(2, 1, m, 3)).tolist() == [1, 1]


def test_exponents():
    assert alpha_exponents(3, 1).tolist() == [1, 3, 5, 7]
    assert beta_exponents(5, 1).tolist() == [6, 18]


def test_field_tables_are_inverse():
    field = get_field(3, 4)
    assert field.log(field.power(range(field.order))).tolist() == list(range(80))
    assert field.log([0, 0, 0, 0]) == field.LOG_ZERO


def test_field_tables_are_read_only():
    with pytest.raises(ValueError):
        get_field(3, 4).power(3)[0] = 2


@pytest.mark.parametrize(
    "function, args, message",
    [
        (bose, (4, 1, 1), "prime"),
        (bose, (3, 0, 1), "positive"),
        (bose, (3, 1, 2), "not primitive"),
        (shift, (5, 1, 1, 7), "not primitive"),
        (shift, (5, 1, 1, 12), "not primitive"),
        (stb_parameters, (5, 1, 2, 6), "not primitive"),
    ],
)
def test_invalid_parameters(function, args, message):
    with pytest.raises(ValueError, match=message):
        function(*args)
