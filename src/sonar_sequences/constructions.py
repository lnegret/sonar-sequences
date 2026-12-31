"""Shift and Bose sonar sequences.

Notation, as in the thesis: q = p^r, alpha is the primitive element of GF(q^2)
given by the default polynomial, theta = alpha^m is any primitive element of
GF(q^2), and beta = alpha^w is any primitive element of GF(q).

All constructions return q integers between 1 and q - 1.
"""

from math import gcd
from operator import index

import numpy as np

from .field import get_field, is_prime


def field_size(p, r):
    """Return q = p^r, or raise ValueError if p and r are not valid."""
    p, r = index(p), index(r)
    if not is_prime(p):
        raise ValueError(f"p must be prime, got {p}")
    if r < 1:
        raise ValueError(f"r must be a positive integer, got {r}")
    return p**r


def check_alpha_exponent(m, q):
    """Return m modulo q^2 - 1, or raise ValueError if alpha^m is not primitive."""
    m = index(m)
    if gcd(m, q**2 - 1) != 1:
        raise ValueError(f"alpha^{m} is not primitive in GF({q}^2); see alpha_exponents")
    return m % (q**2 - 1)


def check_beta_exponent(w, q):
    """Return w modulo q^2 - 1, or raise ValueError if alpha^w is not primitive in GF(q)."""
    w = index(w)
    if w % (q + 1) != 0 or gcd(w // (q + 1), q - 1) != 1:
        raise ValueError(f"alpha^{w} is not primitive in GF({q}); see beta_exponents")
    return w % (q**2 - 1)


def to_residues(values, modulus):
    """Reduce to the residues 1, ..., modulus (modulus is used instead of 0)."""
    if modulus < 1:
        raise ValueError(f"the modulus must be positive, got {modulus}")
    return (np.asarray(values) - 1) % modulus + 1


def alpha_exponents(p, r):
    """All m such that alpha^m is primitive in GF(p^(2r))."""
    order = field_size(p, r) ** 2 - 1
    exponents = np.arange(1, order + 1)
    return exponents[np.gcd(exponents, order) == 1]


def beta_exponents(p, r):
    """All w such that alpha^w is primitive in GF(p^r)."""
    q = field_size(p, r)
    exponents = np.arange(1, q)
    return exponents[np.gcd(exponents, q - 1) == 1] * (q + 1)


def trace_log(field, q, exponents):
    """log_g(x^q + x), the logarithm of the trace of x = alpha^exponents.

    The trace is in GF(q), where g = alpha^(q+1) is a primitive element.
    """
    return field.log(field.power(exponents * q) + field.power(exponents)) // (q + 1)


def positions(p, q):
    """The indices i of the terms: 1, ..., q if p = 2, or -(q-1)/2, ..., (q-1)/2 if p is odd."""
    return np.arange(1, q + 1) if p == 2 else np.arange(q) - (q - 1) // 2


def shift(p, r, m, w):
    """Shift sonar sequence: s_i = log_beta(theta^(iq) + theta^i).

    Here q = p^r, theta = alpha^m and beta = alpha^w, where alpha is a fixed
    primitive element of GF(q^2). See alpha_exponents and beta_exponents for the
    valid values of m and w.

    i runs over 1, ..., q if p = 2, and over -(q-1)/2, ..., (q-1)/2 if p is odd.
    """
    q = field_size(p, r)
    m = check_alpha_exponent(m, q)
    w = check_beta_exponent(w, q)
    field = get_field(p, 2 * r)
    traces = trace_log(field, q, m * positions(p, q))
    # Change of base, from alpha^(q+1) to beta.
    return to_residues(traces * pow(w // (q + 1), -1, q - 1), q - 1)


def bose(p, r, m):
    """Bose sonar sequence, obtained from the Bose Sidon set.

    Here q = p^r and theta = alpha^m, where alpha is a fixed primitive element of
    GF(q^2). See alpha_exponents for the valid values of m.

    The set is {i : theta^i - theta is in GF(q)}. Its elements are sorted by
    their residue modulo q + 1, and the sequence is their quotients by q + 1.
    """
    q = field_size(p, r)
    m = check_alpha_exponent(m, q)
    field = get_field(p, 2 * r)
    i = np.arange(1, q**2)
    log = field.log(field.power(m * i) - field.power(m))
    sidon = i[(log == field.LOG_ZERO) | (log % (q + 1) == 0)]
    sidon = sidon[np.argsort(sidon % (q + 1))]
    return to_residues(sidon // (q + 1), q - 1)


def bose_from_trace(p, r, m):
    """Bose II in the thesis: the Bose sequence, calculated with the trace.

        b_i = log_g(Tr(theta^e) / Tr(theta^i)),  Tr(x) = x^q + x,  g = theta^(q+1)

    Here i takes the same values as in shift, and e is the first of them. The
    result is the same as bose(p, r, m). Because it uses the same traces as the
    Shift sequence, it shows why one can be obtained from the other; see stb.py.
    """
    q = field_size(p, r)
    m = check_alpha_exponent(m, q)
    traces = trace_log(get_field(p, 2 * r), q, m * positions(p, q))
    # Change of base, from alpha^(q+1) to theta^(q+1).
    return to_residues((traces[0] - traces) * pow(m, -1, q - 1), q - 1)
