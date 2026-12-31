from itertools import combinations

import numpy as np
import pytest

from sonar_sequences import (
    bose,
    correlation,
    difference_set,
    difference_triangle,
    is_sonar,
    shift_to_bose,
    sum_set,
)


def test_difference_triangle():
    rows = difference_triangle([1, 4, 2])
    assert [row.tolist() for row in rows] == [[1, 4, 2], [3, -2], [1]]


def test_is_sonar():
    assert is_sonar([1, 2, 4])
    assert not is_sonar([1, 2, 3])
    # Differences 1 and -2 are distinct integers, but equal modulo 3.
    assert is_sonar([1, 2, 0])
    assert not is_sonar([1, 2, 0], modulus=3)


def has_parallelogram(s, modulus):
    """Direct search over pairs of pairs, as in graphss.m."""
    pairs = list(combinations(range(len(s)), 2))
    for (i, j), (k, l) in combinations(pairs, 2):
        if j - i == l - k:
            difference = (s[j] - s[i]) - (s[l] - s[k])
            if difference == 0 or (modulus and difference % modulus == 0):
                return True
    return False


@pytest.mark.parametrize("modulus", [None, 23])
def test_is_sonar_matches_direct_search(modulus):
    rng = np.random.default_rng(0)
    results = []
    for s in rng.integers(1, 24, size=(1000, 7)).tolist():
        results.append(is_sonar(s, modulus))
        assert results[-1] == (not has_parallelogram(s, modulus))
    assert 100 < sum(results) < 900  # both answers are well represented


def test_small_integer_types_do_not_overflow():
    values = [1, 200, 144]
    small = np.array(values, dtype=np.uint8)
    assert is_sonar(small) == is_sonar(values)
    assert difference_set(small).tolist() == difference_set(values).tolist()
    assert sum_set(small).tolist() == sum_set(values).tolist()
    assert correlation(small, small).tolist() == correlation(values, values).tolist()


@pytest.mark.parametrize("modulus", [0, -3])
def test_invalid_modulus(modulus):
    for function in (is_sonar, difference_set, sum_set):
        with pytest.raises(ValueError, match="modulus"):
            function([1, 2, 4], modulus)


def test_invalid_sequences():
    for function in (is_sonar, difference_triangle, difference_set, sum_set):
        with pytest.raises(ValueError, match="non-empty"):
            function([])
        with pytest.raises(TypeError, match="integers"):
            function([1.5, 2.0])
    with pytest.raises(ValueError, match="non-empty"):
        correlation([], [1])
    with pytest.raises(ValueError, match="non-empty"):
        shift_to_bose([], 1, 0)


def test_difference_set():
    points = difference_set([1, 3], modulus=2)
    assert points.tolist() == [[0, 2], [-1, 2], [1, 2], [0, 2]]
    assert difference_set([1, 3]).tolist() == [[0, 0], [-1, -2], [1, 2], [0, 0]]


def test_sum_set():
    assert sum_set([1, 3]).tolist() == [[2, 2], [3, 4], [4, 6]]
    assert sum_set([1, 3], modulus=4).tolist() == [[2, 2], [3, 4], [4, 2]]


def test_correlation_matches_direct_count():
    a, b = [1, 3, 2, 2], [2, 1, 3]
    surface = correlation(a, b)
    points_a = {(value, i) for i, value in enumerate(a)}
    for u in range(-2, 3):
        for v in range(-2, 4):
            moved = {(value + u, i + v) for i, value in enumerate(b)}
            assert surface[u + 2, v + 2] == len(points_a & moved)
    assert surface.sum() == len(a) * len(b)


def test_correlation_thesis_example():
    assert correlation([2, 1, 1], [1, 1, 2]).tolist() == [
        [0, 1, 1, 0, 0],
        [1, 0, 1, 2, 1],
        [0, 1, 1, 0, 0],
    ]


def test_autocorrelation_of_a_sonar_sequence():
    s = bose(7, 1, 37)
    surface = correlation(s, s)
    peak = (s.max() - 1, len(s) - 1)
    assert surface[peak] == len(s)
    surface[peak] = 0
    # Outside the column with no horizontal translation there is at most one.
    assert np.delete(surface, len(s) - 1, axis=1).max() == 1


def test_correlation_rejects_nonpositive_values():
    with pytest.raises(ValueError):
        correlation([0, 1], [1, 2])
