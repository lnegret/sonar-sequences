"""The Python side of the web page."""

import json
import re
import sys
from itertools import product
from pathlib import Path

import pytest

from sonar_sequences import bose, bose_from_trace, is_sonar, shift, stb_parameters

WEB = Path(__file__).parents[1] / "web"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(WEB))
    yield __import__("api")
    sys.modules.pop("api", None)


def test_601_stored_example_is_up_to_date(api):
    """If this fails because api.py changed, write the example again:

    PYTHONPATH=src:web python -c \
      "import api; print(api.construct('shift', 11, 1, 107, 84))" > web/example.json
    """
    stored = json.loads((WEB / "example.json").read_text())
    assert stored == json.loads(api.construct("shift", 11, 1, 107, 84))


def test_602_missing_or_invalid_exponents_are_replaced(api):
    """The new ones give a transformation that moves the dots in both steps."""
    for p, r, m, w in [(5, 1, 2, None), (13, 1, None, None), (7, 2, None, None)]:
        result = json.loads(api.construct("bose", p, r, m, w))
        assert result["m"] in result["alphas"] and result["w"] in result["betas"]
        assert result["stb"]["lam"] != 1 and result["stb"]["mu"] != 0
        assert is_sonar(result["sequence"], result["modulus"])


def test_603_a_repeated_difference_is_located(api):
    assert json.loads(api.check([1, 2, 4]))["parallelogram"] is None
    s = [1, 1, 3, 2, 4, 1]
    result = json.loads(api.check(s))
    assert not result["sonar"]
    i, j, l, k = result["parallelogram"]
    assert j - i == l - k and s[j] - s[i] == s[l] - s[k] and i != k


def test_604_shift_is_transformed_into_bose(api):
    """The steps printed in the thesis for p = 11, theta = alpha^107 and beta = alpha^84."""
    stb = json.loads(api.construct("shift", 11, 1, 107, 84))["stb"]
    assert (stb["lam"], stb["mu"]) == (9, 9)
    assert stb["scaled"] == [1, 2, 7, 10, 2, 1, 1, 8, 4, 8, 6]
    assert stb["result"] == [10, 1, 6, 9, 1, 10, 10, 7, 3, 7, 5]
    assert stb["matches"]
    assert json.loads(api.construct("bose", 11, 1, 107, 84))["stb"] == stb


def test_605_the_worker_loads_every_module():
    """The page lists the files of the package by hand; plotting.py is not used."""
    listed = re.search(r"MODULES = \[(.*?)\]", (WEB / "js" / "worker.js").read_text(), re.S)
    package = WEB.parent / "src" / "sonar_sequences"
    expected = {path.stem for path in package.glob("*.py")} - {"plotting"}
    assert set(re.findall(r'"(\w+)"', listed[1])) == expected


def test_606_the_challenges_have_the_solutions_the_page_says(api):
    """One change repairs the first in two ways; with 1, 2 and 3 the longest has length 6."""
    start = [1, 1, 3, 2, 4, 1]
    changed = [start[:i] + [v] + start[i + 1 :] for i in range(6) for v in range(1, 5)]
    repaired = {tuple(s) for s in changed if json.loads(api.check(s))["sonar"]}
    assert repaired == {(1, 1, 4, 2, 4, 1), (1, 1, 3, 2, 3, 1)}
    longest = [length for length in (6, 7) if any(map(is_sonar, product((1, 2, 3), repeat=length)))]
    assert longest == [6]


def test_607_the_small_example_is_correct():
    """The numbers written in "Why does it work?", recalculated with a + b*sqrt(2) modulo 5."""
    powers = {0: (1, 0)}
    for k in range(1, 25):
        a, b = powers[k - 1]
        powers[k] = ((2 * a + 2 * b) % 5, (a + 2 * b) % 5)  # times theta = 2 + sqrt(2)
    assert len(set(powers.values())) == 24
    log = {2**k % 5: k for k in (1, 2, 3, 4)}
    traces = [2 * powers[i % 24][0] % 5 for i in range(-2, 3)]
    quotients = [traces[0] * pow(t, -1, 5) % 5 for t in traces]
    sidon = [k for k in range(1, 25) if powers[k][1] == powers[1][1]]
    ordered = sorted(sidon, key=lambda k: k % 6)

    def write(values):
        return ", ".join(map(str, values))

    def row(name, values):
        cells = "".join(f"<td>{value}</td>" for value in values)
        return f'<th scope="row">{name}</th>{cells}'

    s, b = shift(5, 1, 1, 6).tolist(), bose(5, 1, 1).tolist()
    assert [log[t] for t in traces] == s
    assert [log[t] for t in quotients] == bose_from_trace(5, 1, 1).tolist() == b
    lam, mu = stb_parameters(5, 1, 1, 6)
    page = (WEB / "index.html").read_text()
    for text in (
        f"Shift = {write(s)}<",
        f"Bose = {write(b)}<",
        f"Bose II = {write(b)}<",
        row("Trace", traces),
        row("Logarithm: Shift", s),
        row("3 ÷ trace", quotients),
        row("Logarithm: Bose II", b),
        f"exponents are {write(sidon)}.",
        f"dividing by 6: {write(ordered)}.",
        f"division by 6: {write(k // 6 for k in ordered)}.",
        f"λ = {lam} and μ = {mu}",
    ):
        assert text in page


def test_608_not_every_multiplier_works():
    """The example in "Curious?"."""
    s = shift(11, 1, 107, 84)
    doubled = [(2 * value - 1) % 10 + 1 for value in s.tolist()]
    assert not is_sonar(doubled)
    page = (WEB / "index.html").read_text()
    assert " ".join(map(str, s)) in page and " ".join(map(str, doubled)) in page
