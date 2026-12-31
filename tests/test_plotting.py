"""What the plots draw."""

import pytest

matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from sonar_sequences.plotting import plot_correlation


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def test_501_axes_are_named_as_in_the_thesis():
    ax = plot_correlation([2, 1, 1], [1, 1, 2])
    assert (ax.get_xlabel(), ax.get_ylabel()) == ("v", "u")
    assert ax.get_zlim()[1] >= 2
    ax.figure.canvas.draw()


def test_502_bars_match_the_thesis_example(monkeypatch):
    ax = plt.figure().add_subplot(projection="3d")
    calls = []
    monkeypatch.setattr(ax, "bar3d", lambda *args, **kwargs: calls.append(args))
    plot_correlation([2, 1, 1], [1, 1, 2], ax=ax)
    [(x, y, z, dx, dy, height)] = calls
    bars = {
        (round(u), round(v)): int(h) for u, v, h in zip(y + dy / 2, x + dx / 2, height)
    }
    expected = [[0, 1, 1, 0, 0], [1, 0, 1, 2, 1], [0, 1, 1, 0, 0]]
    assert z == 0
    assert bars == {
        (u, v): h for u, row in enumerate(expected, 1) for v, h in enumerate(row, 1)
    }
    assert ax.yaxis_inverted()


def test_503_autocorrelation_uses_the_given_axes():
    ax = plt.figure().add_subplot(projection="3d")
    assert plot_correlation([1, 2, 4], ax=ax) is ax
    assert ax.get_zlim()[1] >= 3
