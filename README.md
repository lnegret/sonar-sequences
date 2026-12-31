# Sonar sequences: from Shift to Bose

Python code to build **Shift** and **Bose** sonar sequences and to obtain a Bose
sequence directly from a Shift sequence. It is a Python version of the MATLAB
programs written for our undergraduate thesis, which are also included.

**[Open the interactive page](https://lnegret.github.io/sonar-sequences/)**: move the
dots, build your own sequence and watch Shift become Bose. Nothing to install.

## What is a sonar sequence?

A sonar sequence is a list of integers s₁, …, sₙ in which, for each fixed
distance h ≥ 1, the differences sᵢ₊ₕ − sᵢ are all distinct. Differences for
different values of h may be equal. If, for each h, the differences are also
distinct modulo M, the sequence is *sonar modulo M*.

If we draw the sequence as points on a grid and move a copy of it to a different
position, the copy and the original coincide in at most one point. This is useful
in sonar and radar, where a signal is compared with its echo.

![Autocorrelation of a Bose sequence](docs/images/autocorrelation.png)

*Autocorrelation of `bose(7, 1, 37)`: the number of coinciding points (Ψ) for
each vertical (u) and horizontal (v) move. The peak, 7, is the position without
movement; everywhere else there is at most 1.*

## The three constructions

Let q = pʳ, with p prime, θ a primitive element of GF(q²), β one of GF(q), and
Tr(x) = x^q + x, the trace. Each construction gives q integers, sonar modulo
q − 1.

| Construction | Idea | Function |
|---|---|---|
| Shift | logarithms, in base β, of the traces Tr(θⁱ) | `shift` |
| Bose | quotients by q + 1 of a Sidon set, ordered by remainder | `bose` |
| Bose II | logarithms, in base θ^(q+1), of a fixed trace divided by Tr(θⁱ) | `bose_from_trace` |

Shift and Bose were already known. Bose II is from this thesis: it gives the same
sequence as Bose, but uses the same traces as Shift. That is why one can be
turned into the other.

## The main result

The thesis shows that, when both use the same primitive element of
GF(q²), a Bose sequence B can be obtained from a Shift sequence S:

**B ≡ λS + μ (mod q − 1)**

It also gives explicit formulas for λ and μ, implemented in `stb_parameters`.

## Installation

Python 3.10 or later is required.

```bash
git clone https://github.com/lnegret/sonar-sequences.git
cd sonar-sequences
pip install ".[plot]"
```

Use `pip install .` if you do not need plots.

## Example

```python
from sonar_sequences import bose, is_sonar, shift, shift_to_bose, stb_parameters

p, r = 11, 1     # q = 11
m, w = 107, 84   # exponents of the primitive elements (see below)

S = shift(p, r, m, w)                  # [9 8 3 10 8 9 9 2 6 2 4]
lam, mu = stb_parameters(p, r, m, w)   # (9, 9)

shift_to_bose(S, lam, mu)              # [10 1 6 9 1 10 10 7 3 7 5]
bose(p, r, m)                          # the same sequence

is_sonar(S, modulus=10)                # True
```

A *primitive element* is one whose powers give all the nonzero elements of a
field. The program chooses a fixed primitive element α of GF(q²). Then:

- `m` selects αᵐ, a primitive element of GF(q²). `alpha_exponents(p, r)` lists the
  valid values.
- `w` selects αʷ, a primitive element of GF(q). `beta_exponents(p, r)` lists the
  valid values. For example, `beta_exponents(7, 1)` gives `[8 40]`.

To draw a correlation surface:

```python
import matplotlib.pyplot as plt
from sonar_sequences import bose
from sonar_sequences.plotting import plot_correlation

plot_correlation(bose(7, 1, 37))
plt.show()
```

Use `plot_correlation(a, b)` to compare two sequences. The limit of one
coincidence applies only to a sequence and its own copy.

## Functions

| Function | Purpose |
|---|---|
| `alpha_exponents`, `beta_exponents` | Exponents of the primitive elements |
| `shift`, `bose`, `bose_from_trace` | Build the sequences |
| `stb_parameters`, `shift_to_bose` | Obtain Bose from Shift |
| `is_sonar` | Check the sonar property |
| `difference_triangle`, `difference_set`, `sum_set` | Study differences and sums |
| `correlation`, `plot_correlation` | Calculate and draw the correlation |

`plot_correlation` is in `sonar_sequences.plotting`; the others can be imported
directly from `sonar_sequences`.

## Interactive page

The folder `web/` has the [interactive page](https://lnegret.github.io/sonar-sequences/) to move the dots, see the correlation in 3D and
watch a Shift sequence become a Bose sequence. It runs this package in the
browser. To open it on your computer, run this in the project folder and visit
<http://localhost:8000/web/>:

```bash
python -m http.server 8000 --bind 127.0.0.1
```

## Where things are

| What | Where |
|---|---|
| `src/sonar_sequences/field.py` | finite fields |
| `src/sonar_sequences/constructions.py` | Shift, Bose, Bose II and their valid exponents |
| `src/sonar_sequences/stb.py` | from Shift to Bose: λ and μ |
| `src/sonar_sequences/properties.py` | sonar property, differences, sums and correlation |
| `src/sonar_sequences/plotting.py` | the correlation plot |
| `web/` | the page; `api.py` connects it with the package |
| `matlab/` | the original programs of the thesis |
| `tests/` | the expected behaviour, numbered by file |

The original programs correspond to these functions. `shift.m` and `bose.m` need
the Communications Toolbox.

| MATLAB | Python |
|---|---|
| `alpha.m`, `beta.m` | `alpha_exponents`, `beta_exponents` |
| `shift.m`, `bose.m` | `shift`, `bose` |
| `correlacion.m` | `correlation`, `plot_correlation` |
| `resta.m`, `suma.m` | `difference_set`, `sum_set` (without the plot) |
| `triangulo.m` | `difference_triangle` |
| `graphss.m` | `is_sonar`; the page draws the dots and the parallelogram |

Bose II has no program in `matlab/`; it was written in Python from the thesis.

## Tests and limitations

```bash
pip install -e ".[test]"
pytest
```

The tests are numbered by file: 1xx field, 2xx constructions, 3xx Shift to Bose,
4xx properties, 5xx plots, 6xx web page and 7xx numerical examples printed in the
thesis.

The Python results have not been compared with a direct run of the MATLAB
programs. Calculations are practical up to a sequence length of about 500, and
plots up to about 100.

## Authors and thesis

Luis Jehiel Negret Trujillo and Juan Sebastián Valero Bedoya.
*Otra forma de construir la secuencia sonar tipo Bose a partir de la secuencia
sonar tipo Shift*. Undergraduate thesis, Universidad del Tolima, Colombia, 2020.
Awarded the *laureada* distinction, the highest for a thesis at the university.

Advisors: Héctor Andrés Granada Díaz and Nidia Yadira Caicedo Bravo.

The Python version was written with the help of Claude, an AI assistant.

## License

The code, including the original MATLAB programs, is available under the
[MIT license](LICENSE).

## References

- O. Moreno, R. A. Games and H. Taylor (1993). Sonar sequences from Costas arrays
  and the best known sonar sequences with up to 100 symbols. *IEEE Transactions
  on Information Theory*, 39(6), 1985–1987.
- D. F. Ruiz, C. A. Trujillo and Y. Caicedo (2014). New constructions of sonar
  sequences. *IJBAS-IJENS*, 14(1), 12–16.
