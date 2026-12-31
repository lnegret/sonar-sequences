"""Properties of sonar sequences.

Where a function takes ``modulus``, None means ordinary integers. Shift and Bose
sequences of length q are sonar modulo q - 1.
"""

import numpy as np

from .constructions import to_residues


def as_sequence(values):
    """Return the values as an int64 array, or raise if they are not a sequence."""
    values = np.asarray(values)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("a sequence must be a non-empty list of integers")
    if not np.issubdtype(values.dtype, np.integer):
        raise TypeError("a sequence must contain only integers")
    return values.astype(np.int64)


def difference_triangle(sequence):
    """Rows of the difference triangle; row h holds s[i + h] - s[i].

    Row 0 is the sequence itself.
    """
    s = as_sequence(sequence)
    return [s.copy()] + [s[h:] - s[:-h] for h in range(1, len(s))]


def is_sonar(sequence, modulus=None):
    """True if no row of the difference triangle repeats a value.

    Without a modulus, this is the same as having no parallelogram in the
    matrix representation of the sequence. Degenerate parallelograms, such as
    three equally spaced points on a line, count too.
    """
    rows = difference_triangle(sequence)
    if modulus is not None:
        rows = [to_residues(row, modulus) for row in rows]
    return all(len(np.unique(row)) == len(row) for row in rows[1:])


def difference_set(sequence, modulus=None):
    """Points (j - i, s_j - s_i) for every ordered pair, one per row.

    Pairs with i = j are included, as in the program printed in the thesis.
    With a modulus, the second coordinate is a residue in 1, ..., modulus.
    """
    s = as_sequence(sequence)
    j, i = np.indices((len(s), len(s))).reshape(2, -1)
    values = s[j] - s[i]
    if modulus is not None:
        values = to_residues(values, modulus)
    return np.column_stack([j - i, values])


def sum_set(sequence, modulus=None):
    """Points (i + j, s_i + s_j) for i <= j, with positions counted from 1.

    With a modulus, the second coordinate is a residue in 1, ..., modulus.
    """
    s = as_sequence(sequence)
    j, i = np.tril_indices(len(s))
    values = s[i] + s[j]
    if modulus is not None:
        values = to_residues(values, modulus)
    return np.column_stack([i + j + 2, values])


def correlation(a, b):
    """Correlation surface: coincidences between ``a`` and every translation of ``b``.

    Entry [u + max(b) - 1, v + len(b) - 1] counts the points that coincide when
    b is moved u rows and v columns. Values must be positive integers.
    """
    a, b = as_sequence(a), as_sequence(b)
    if a.min() < 1 or b.min() < 1:
        raise ValueError("sequences must contain positive integers")
    surface = np.zeros((a.max() + b.max() - 1, len(a) + len(b) - 1), dtype=np.int64)
    rows = a[:, None] - b[None, :] + b.max() - 1
    columns = np.arange(len(a))[:, None] - np.arange(len(b))[None, :] + len(b) - 1
    np.add.at(surface, (rows, columns), 1)
    return surface
