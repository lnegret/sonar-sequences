"""Functions called by the web page. Each one returns a JSON string."""

import json

from sonar_sequences import (
    alpha_exponents,
    beta_exponents,
    bose,
    correlation,
    difference_triangle,
    is_sonar,
    shift,
    shift_to_bose,
    stb_parameters,
)
from sonar_sequences.constructions import to_residues


def find_parallelogram(sequence):
    """Positions of four points that form a parallelogram, or None.

    The points i, i + h, k + h, k satisfy s[i + h] - s[i] = s[k + h] - s[k].
    """
    for h, row in enumerate(difference_triangle(sequence)[1:], 1):
        first = {}
        for k, difference in enumerate(row.tolist()):
            if difference in first:
                i = first[difference]
                return [i, i + h, k + h, k]
            first[difference] = k
    return None


def describe(sequence):
    """Everything the page draws for a sequence."""
    return {
        "sequence": [int(value) for value in sequence],
        "sonar": is_sonar(sequence),
        "parallelogram": find_parallelogram(sequence),
        "surface": correlation(sequence, sequence).tolist(),
    }


def default_exponents(p, r):
    """The first m and w whose transformation from Shift to Bose has something to show."""
    pairs = [
        (m, w)
        for m in alpha_exponents(p, r).tolist()[:60]
        for w in beta_exponents(p, r).tolist()
    ]
    for m, w in pairs:
        lam, mu = stb_parameters(p, r, m, w)
        if lam != 1 and mu != 0:
            return m, w
    return pairs[0]


def transform(p, r, m, w):
    """The steps from a Shift sequence to the Bose sequence with the same p, r and m."""
    sequence = shift(p, r, m, w)
    lam, mu = stb_parameters(p, r, m, w)
    result = shift_to_bose(sequence, lam, mu).tolist()
    return {
        "shift": sequence.tolist(),
        "lam": lam,
        "mu": mu,
        "scaled": to_residues(lam * sequence, p**r - 1).tolist(),
        "result": result,
        "matches": result == bose(p, r, m).tolist(),
    }


def construct(kind, p, r, m=None, w=None):
    """Build a Shift or Bose sequence; missing or invalid exponents are replaced."""
    alphas = alpha_exponents(p, r).tolist()
    betas = beta_exponents(p, r).tolist()
    if m not in alphas or w not in betas:
        m, w = default_exponents(p, r)
    sequence = shift(p, r, m, w) if kind == "shift" else bose(p, r, m)
    return json.dumps(
        {
            **describe(sequence),
            "kind": kind,
            "p": p,
            "r": r,
            "m": m,
            "w": w,
            "alphas": alphas,
            "betas": betas,
            "modulus": p**r - 1,
            "stb": transform(p, r, m, w),
        }
    )


def check(sequence):
    """Describe a sequence written by the visitor."""
    return json.dumps({**describe(list(sequence)), "kind": "custom"})
