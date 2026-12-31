"""Finite fields GF(p^n), represented by the powers of a primitive element.

The field is built from the primitive polynomial f with the smallest integer
representation f(p), as defined in the thesis; another choice would give
different sequences. This reproduces the examples printed in the thesis. The
original programs use MATLAB's default polynomial, which has not been compared
with this one and may differ in large fields.

The search for the polynomial is simple rather than fast. It is practical up to
about 500^2 elements (sequences of length 500); beyond that, it can take from
several seconds to minutes and a lot of memory.
"""

from functools import lru_cache

import numpy as np


def is_prime(n):
    """Return True if n is a prime number."""
    return n >= 2 and all(n % d for d in range(2, int(n**0.5) + 1))


def _powers_of_x(coeffs, p):
    """Powers x^0, x^1, ... modulo a monic polynomial, or None if x is not primitive.

    ``coeffs`` holds the coefficients below the leading one, constant term first.
    """
    n = len(coeffs)
    order = p**n - 1
    one = [1] + [0] * (n - 1)
    element = one
    powers = []
    for _ in range(order):
        powers.append(element)
        # Multiply by x, then replace x^n using the polynomial.
        top = element[-1]
        element = [(a - top * c) % p for a, c in zip([0] + element[:-1], coeffs)]
        if element == one:
            break
    return powers if len(powers) == order and element == one else None


class Field:
    """GF(p^n) with tables of powers and logarithms in base alpha.

    alpha is a root of the primitive polynomial. The logarithm of zero, which
    does not exist, is stored as ``Field.LOG_ZERO``.
    """

    LOG_ZERO = -1

    def __init__(self, p, n):
        self.p = p
        self.n = n
        self.order = p**n - 1
        for number in range(1, p**n):
            coeffs = [number // p**i % p for i in range(n)]
            if coeffs[0] == 0:
                continue  # divisible by x
            powers = _powers_of_x(coeffs, p)
            if powers is not None:
                break
        self.polynomial = tuple(coeffs) + (1,)
        self._powers = np.array(powers, dtype=np.int64)
        # Each element is identified by its coefficients read as digits in base p.
        self._weights = p ** np.arange(n, dtype=np.int64)
        self._logs = np.full(p**n, self.LOG_ZERO, dtype=np.int64)
        self._logs[self._powers @ self._weights] = np.arange(self.order)
        # Fields are cached and shared, so their tables must not change.
        for table in (self._powers, self._weights, self._logs):
            table.setflags(write=False)

    def power(self, exponent):
        """Coefficients of alpha^exponent (constant term first)."""
        return self._powers[np.asarray(exponent) % self.order]

    def log(self, element):
        """Logarithm in base alpha of elements given by their coefficients."""
        return self._logs[(np.asarray(element) % self.p) @ self._weights]


@lru_cache(maxsize=16)
def get_field(p, n):
    """Return GF(p^n), reusing the tables if they were already built."""
    return Field(int(p), int(n))
