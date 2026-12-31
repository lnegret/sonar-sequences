"""How a Shift sequence becomes a Bose sequence (stb.py), the main result of the thesis."""

import pytest

from sonar_sequences import (
    alpha_exponents,
    beta_exponents,
    bose,
    shift,
    shift_to_bose,
    stb_parameters,
)

FIELDS = [(2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (5, 1), (7, 1), (11, 1), (13, 1), (5, 2)]


@pytest.mark.parametrize("p, r", FIELDS)
def test_301_the_formula_turns_shift_into_bose(p, r):
    for m in alpha_exponents(p, r)[:12].tolist():
        b = bose(p, r, m).tolist()
        for w in beta_exponents(p, r)[:4].tolist():
            lam, mu = stb_parameters(p, r, m, w)
            assert shift_to_bose(shift(p, r, m, w), lam, mu).tolist() == b


def test_302_the_smallest_field_works_too():
    for m in (1, 2):
        s = shift(2, 1, m, 3)
        assert shift_to_bose(s, *stb_parameters(2, 1, m, 3)).tolist() == [1, 1]


def test_303_exponents_can_be_used_directly():
    """NumPy integers are accepted, and the parameters are ordinary integers."""
    m, w = alpha_exponents(3, 2)[1], beta_exponents(3, 2)[-1]
    lam, mu = stb_parameters(3, 2, m, w)
    assert type(lam) is int and type(mu) is int
    assert (lam, mu) == stb_parameters(3, 2, int(m), int(w))


@pytest.mark.parametrize("turns", [-1, 1, 3 * 10**17, 10**30])
def test_304_exponents_are_periodic(turns):
    m, w = 7 + 24 * turns, 6 + 24 * turns
    assert stb_parameters(5, 1, m, w) == stb_parameters(5, 1, 7, 6)


def test_305_invalid_input_is_explained():
    with pytest.raises(ValueError, match="not primitive"):
        stb_parameters(5, 1, 2, 6)
    with pytest.raises(ValueError, match="non-empty"):
        shift_to_bose([], 1, 0)
