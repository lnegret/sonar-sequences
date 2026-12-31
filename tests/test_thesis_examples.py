"""Numerical examples printed in the thesis."""

import pytest

from sonar_sequences import bose, bose_from_trace, shift, shift_to_bose, stb_parameters

SHIFT = {
    (3, 3, 31, 84): [4, 23, 5, 12, 26, 10, 5, 9, 8, 25, 26, 3, 26, 13, 19, 15, 5, 23,
                     25, 19, 8, 6, 15, 20, 6, 17, 17],
    (17, 1, 175, 126): [11, 5, 5, 3, 10, 6, 12, 1, 2, 10, 14, 1, 14, 16, 11, 4, 3],
    (17, 1, 175, 198): [7, 9, 9, 15, 2, 14, 12, 5, 10, 2, 6, 5, 6, 16, 7, 4, 15],
    (2, 4, 62, 34): [1, 2, 6, 4, 13, 12, 2, 8, 1, 11, 7, 9, 1, 4, 1, 1],
    (11, 1, 107, 84): [9, 8, 3, 10, 8, 9, 9, 2, 6, 2, 4],
}

BOSE = {
    (5, 2, 47): [24, 18, 4, 19, 18, 24, 3, 12, 10, 12, 16, 8, 19, 7, 14, 9, 6, 7, 21,
                 17, 10, 10, 18, 7, 12],
    (17, 1, 175): [16, 6, 6, 8, 9, 13, 7, 10, 1, 9, 5, 10, 5, 3, 16, 15, 8],
    (2, 4, 62): [15, 14, 10, 12, 3, 4, 14, 8, 15, 5, 9, 7, 15, 12, 15, 15],
    (11, 1, 107): [10, 1, 6, 9, 1, 10, 10, 7, 3, 7, 5],
}

# (lam, mu) as printed in the thesis.
STB = {
    (17, 1, 175, 126): (7, 3),
    (17, 1, 175, 198): (11, 3),
    (2, 4, 62, 34): (14, 1),
    (11, 1, 107, 84): (9, 9),
}


@pytest.mark.parametrize("args", SHIFT)
def test_701_shift(args):
    assert shift(*args).tolist() == SHIFT[args]


@pytest.mark.parametrize("args", BOSE)
def test_702_bose(args):
    assert bose(*args).tolist() == BOSE[args]


@pytest.mark.parametrize("args", STB)
def test_703_stb(args):
    assert stb_parameters(*args) == STB[args]
    assert shift_to_bose(SHIFT[args], *STB[args]).tolist() == BOSE[args[:3]]


def test_704_bose_from_the_trace():
    """Bose II for p = 11 and theta = alpha; the thesis obtains the same with both methods."""
    expected = [10, 5, 8, 7, 9, 10, 8, 5, 5, 1, 5]
    assert bose_from_trace(11, 1, 1).tolist() == bose(11, 1, 1).tolist() == expected
