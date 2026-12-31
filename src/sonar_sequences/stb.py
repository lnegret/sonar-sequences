"""The STB (Shift to Bose) function: B = lam * S + mu modulo q - 1."""

from .constructions import (
    check_alpha_exponent,
    check_beta_exponent,
    field_size,
    positions,
    to_residues,
    trace_log,
)
from .field import get_field
from .properties import as_sequence


def stb_parameters(p, r, m, w):
    """Return (lam, mu) such that bose(p, r, m) = lam * shift(p, r, m, w) + mu.

    With g = alpha^(q+1) and x = m mod (q - 1), the theorem states, modulo q - 1:

        lam = log_g(beta^(q-2)) / x
        mu  = log_g(theta^(eq) + theta^e) / x

    where e = 1 if p = 2, and e = -(q-1)/2 if p is odd. The reason is that
    bose_from_trace and shift use the same traces.
    """
    q = field_size(p, r)
    m = check_alpha_exponent(m, q)
    w = check_beta_exponent(w, q)
    field = get_field(p, 2 * r)
    x_inverse = pow(m, -1, q - 1)
    lam = w // (q + 1) * (q - 2) * x_inverse % (q - 1)
    e = int(positions(p, q)[0])
    mu = int(trace_log(field, q, m * e)) * x_inverse % (q - 1)
    return lam, mu


def shift_to_bose(sequence, lam, mu):
    """Apply lam * S + mu to a Shift sequence of length q, modulo q - 1."""
    sequence = as_sequence(sequence)
    return to_residues(lam * sequence + mu, len(sequence) - 1)
