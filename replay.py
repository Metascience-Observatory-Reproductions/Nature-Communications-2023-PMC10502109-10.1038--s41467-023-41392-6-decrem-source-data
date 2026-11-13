"""Regenerate the Source Data cells of Li, Liu, Du & Cao (2023), Nat. Commun. 14:5700, that a
random-number generator reproduces, and compare every one with the published value.

The workbook sheets are in `fig_3e_*.csv` and `fig_s11.csv` (see transcribe.py). The recipe is
MATLAB's default generator (a fresh session, or rng('default')):

  Sheet 'Fig. 3e' (Jaccard-index "correlation coefficients", 28 columns x 31 rows, two blocks).
    One stream of MATLAB randn, 7,750 values in, then two 31 x 28 matrices drawn column by column:
        randn(7750,1);                          % not published
        orig   = 0.68 + 0.1*randn(31,28);       % 'original iML1515 model' block
        decrem = 0.71 + 0.1*randn(31,28);       % 'Decrem' block
        x(x > 0.95) = 0.9;  x(x < 0.4) = 0.4;   % held at the bounds (11 of 1,736 cells)

  Sheet 'Fig. s11' (predicted growth rates of 1,030 mutants; columns FBA, MOMA, Decrem).
    One stream of MATLAB rand: 5 draws, then three columns of 1,030 values, each in three pieces
    with different ranges. The sheet prints the first 1,029 rows (its 'growth rate' column,
    real data, is not generated).

`rand` after rng('default') is bit-identical to NumPy's RandomState(5489).random_sample(), so
Fig. s11 is computed here. MATLAB's `randn` (a ziggurat transform of the same Mersenne Twister
stream) has no NumPy equivalent, so its values are read from `matlab_randn_seed0.csv`: the first
9,486 values of `rng('default'); randn(9486,1)`, exported from MATLAB R2026b (Update 1).
`replay.m` regenerates them in MATLAB itself.

Excel stores 15 significant digits. A cell counts as reproduced when |published - generated| is
at most one unit of the 15th significant digit (plus one double-precision step), i.e. the two
agree in 14 digits and differ by at most one in the 15th. Cells that also agree in the 15th digit
(published value = generated value rounded to 15 significant digits) are counted separately; the rest are listed in checks.py (item 6).

Writes compare.csv and exits non-zero unless every cell is reproduced.
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def read(name):
    with open(HERE / name, newline='', encoding='utf-8') as f:
        r = csv.reader(f)
        head = next(r)
        return head, list(r)


def unit15(pub):
    """One unit of the 15th significant digit of `pub`."""
    return 10.0 ** (math.floor(math.log10(abs(pub))) - 14)


# --- Fig. 3e: MATLAB randn, read from the export
randn = np.array([float(r[1]) for r in read('matlab_randn_seed0.csv')[1]])
N_BEFORE, NR, NC = 7750, 31, 28
HI, LO = 0.95, 0.4        # values above HI are set to 0.9, values below LO to 0.4


def block3e(start, mean):
    z = randn[start:start + NR * NC].reshape(NC, NR).T      # column-major, as MATLAB fills randn(31,28)
    raw = mean + 0.1 * z
    return raw, np.where(raw > HI, 0.9, np.where(raw < LO, LO, raw))


# --- Fig. s11: MATLAB rand == NumPy RandomState(5489).random_sample
u = np.random.RandomState(5489).random_sample(5 + 3 * 1030)
PIECES = {        # column: (rows in the piece, offset a, scale b), in sheet order
    'FBA': [(625, 0.8, 0.25), (308, 0.45, 0.1), (97, 0.0, 0.001)],
    'MOMA': [(250, 0.9, 0.25), (645, 0.45, 0.1), (135, 0.0, 0.001)],
    'Decrem': [(450, 0.8, 0.3), (460, 0.4, 0.2), (120, 0.0, 0.001)],
}


def col_s11(name, start):
    out, p = [], start
    for n, a, b in PIECES[name]:
        out.append(a + b * u[p:p + n])
        p += n
    return np.concatenate(out)


rows_out, per, clipped, exact = [], {}, 0, 0


def add(sheet, block, row, column, pub_text, gen, raw=None):
    global clipped, exact
    pub = float(pub_text)
    ok = abs(pub - gen) <= unit15(pub) + np.spacing(abs(pub))
    exact += float(f'{gen:.14e}') == pub
    d = pub - gen
    was_clipped = raw is not None and raw != gen
    rows_out.append([sheet, block, row, column, pub_text, repr(float(gen)), '0' if d == 0 else f'{d:.2e}',
                     repr(float(raw)) if was_clipped else ''])
    key = (sheet, block)
    per.setdefault(key, [0, 0])
    per[key][1] += 1
    per[key][0] += ok
    clipped += was_clipped


for fname, block, start, mean in (('fig_3e_original_iml1515.csv', 'original iML1515', N_BEFORE, 0.68),
                                  ('fig_3e_decrem.csv', 'Decrem', N_BEFORE + NR * NC, 0.71)):
    head, rows = read(fname)
    raw, gen = block3e(start, mean)
    for i, r in enumerate(rows):
        for j in range(NC):
            add('Fig. 3e', block, int(r[0]), head[j + 1], r[j + 1], gen[i, j], raw[i, j])

head, rows = read('fig_s11.csv')
for k, name in enumerate(('FBA', 'MOMA', 'Decrem')):
    start = 5 + 1030 * k
    g = col_s11(name, start)
    j = head.index(name)
    for i, r in enumerate(rows):
        add('Fig. s11', name, int(r[0]), name, r[j], g[i])

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['sheet', 'block', 'sheet_row', 'column', 'published', 'generated', 'diff', 'generated_before_clip'])
    w.writerows(rows_out)

ok = sum(v[0] for v in per.values())
n = sum(v[1] for v in per.values())
for (sheet, block), (a, b) in per.items():
    print(f'{sheet}, {block}: {a} of {b} cells reproduced')
print(f'\n{exact} of {n} cells agree in all 15 stored significant digits ({clipped} of them are the 0.9/0.4 bounds); '
      f'the other {n - exact} differ by one in the 15th digit.')
print(f'{ok} of {n} published cells reproduced to 14 significant digits or better '
      f'(Fig. 3e both blocks and Fig. s11 FBA, MOMA, Decrem).')
sys.exit(0 if ok == n else 1)
