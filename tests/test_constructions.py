"""How the Shift and Bose sequences (constructions.py) must behave."""

import pytest

from sonar_sequences import (
    alpha_exponents,
    beta_exponents,
    bose,
    bose_from_trace,
    is_sonar,
    shift,
)

FIELDS = [(2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (5, 1), (7, 1), (11, 1), (13, 1), (5, 2)]


@pytest.mark.parametrize("p, r", FIELDS)
def test_201_shift_and_bose_are_sonar(p, r):
    q = p**r
    for m in alpha_exponents(p, r)[:12].tolist():
        b = bose(p, r, m)
        assert len(b) == q and b.min() >= 1 and b.max() <= q - 1
        assert is_sonar(b, q - 1)
        for w in beta_exponents(p, r)[:4].tolist():
            s = shift(p, r, m, w)
            assert len(s) == q and s.min() >= 1 and s.max() <= q - 1
            assert is_sonar(s, q - 1)


@pytest.mark.parametrize("p, r", [(5, 1), (2, 3), (3, 2)])
def test_202_exponents_can_be_used_directly(p, r):
    """Values taken from the exponent arrays are NumPy integers."""
    m, w = alpha_exponents(p, r)[1], beta_exponents(p, r)[-1]
    assert shift(p, r, m, w).tolist() == shift(p, r, int(m), int(w)).tolist()
    assert bose(p, r, m).tolist() == bose(p, r, int(m)).tolist()


@pytest.mark.parametrize("turns", [-1, 1, 3 * 10**17, 10**30])
def test_203_exponents_are_periodic(turns):
    m, w = 7 + 24 * turns, 6 + 24 * turns
    assert shift(5, 1, m, w).tolist() == shift(5, 1, 7, 6).tolist()
    assert bose(5, 1, m).tolist() == bose(5, 1, 7).tolist()


def test_204_smallest_field():
    """For q = 2 the modulus is 1, so the only possible sequence is [1, 1]."""
    assert alpha_exponents(2, 1).tolist() == [1, 2]
    assert beta_exponents(2, 1).tolist() == [3]
    for m in (1, 2):
        s, b = shift(2, 1, m, 3), bose(2, 1, m)
        assert s.tolist() == b.tolist() == [1, 1]
        assert is_sonar(s, 1)


def test_205_valid_exponents_are_listed():
    assert alpha_exponents(3, 1).tolist() == [1, 3, 5, 7]
    assert beta_exponents(5, 1).tolist() == [6, 18]


@pytest.mark.parametrize(
    "function, args, message",
    [
        (bose, (4, 1, 1), "prime"),
        (bose, (3, 0, 1), "positive"),
        (bose, (3, 1, 2), "not primitive"),
        (bose_from_trace, (3, 1, 2), "not primitive"),
        (shift, (5, 1, 1, 7), "not primitive"),
        (shift, (5, 1, 1, 12), "not primitive"),
    ],
)
def test_206_invalid_parameters(function, args, message):
    with pytest.raises(ValueError, match=message):
        function(*args)


@pytest.mark.parametrize("p, r", [(2, 1), *FIELDS])
def test_207_bose_from_the_trace_is_bose(p, r):
    """Two independent calculations: the trace, and the Sidon set used by bose."""
    for m in alpha_exponents(p, r).tolist():
        assert bose_from_trace(p, r, m).tolist() == bose(p, r, m).tolist()
