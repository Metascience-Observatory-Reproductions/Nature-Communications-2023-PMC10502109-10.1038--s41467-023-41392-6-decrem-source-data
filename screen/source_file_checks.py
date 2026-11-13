"""Checks that need the downloaded workbooks in ../sources/ (not committed; openpyxl required).

A. Every numeric run of 15 or more cells in every sheet of the Source Data file
   (41467_2023_41392_MOESM13_ESM.xlsx) is slid along the first 9,486 values of MATLAB's
   randn stream and the first 20,000 values of its rand stream (rng default). The largest
   |Pearson r| of each run with any window is kept; runs above 0.97 are listed.
B. Supplementary Data 3 (MOESM7, sheet 'E.coli experimental flux') against the columns of Fig. 3e.
C. Supplementary Data 8 (MOESM12, sheet '1030 mutant genes') against the 'growth rate' column of
   Fig. s11.
"""
import csv
from pathlib import Path

import numpy as np
import openpyxl

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / 'sources'
randn = np.array([float(r['randn']) for r in csv.DictReader(open(HERE.parent / 'matlab_randn_seed0.csv'))])
streams = {'randn (rng default)': randn, 'rand (rng default)': np.random.RandomState(5489).random_sample(20000)}


def xcorr(stream, col):
    n, L = len(col), len(stream)
    c = (col - col.mean()) / col.std()
    N = 1 << int(np.ceil(np.log2(L + n)))
    num = np.fft.irfft(np.fft.rfft(stream, N) * np.conj(np.fft.rfft(c, N)), N)[:L - n + 1]
    cs, cs2 = np.cumsum(np.r_[0, stream]), np.cumsum(np.r_[0, stream ** 2])
    var = (cs2[n:] - cs2[:-n]) / n - ((cs[n:] - cs[:-n]) / n) ** 2
    return num / n / np.sqrt(np.maximum(var, 1e-300))


print('A. runs of >= 15 numeric cells against the streams')
wb = openpyxl.load_workbook(SRC / '41467_2023_41392_MOESM13_ESM.xlsx', data_only=True, read_only=True)
runs, hits = 0, []
for ws in wb:
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    for j in range(max((len(r) for r in rows), default=0)):
        col, start, cur = [r[j] if j < len(r) else None for r in rows], None, []
        for i, v in enumerate(col + [None]):
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                start = i if start is None else start
                cur.append(float(v))
                continue
            if len(cur) >= 15 and np.std(cur) > 0:
                runs += 1
                for nm, s in streams.items():
                    cc = xcorr(s, np.array(cur))
                    k = int(np.argmax(np.abs(cc)))
                    if abs(cc[k]) > 0.97:
                        hits.append((ws.title, j + 1, start + 1, len(cur), nm, k, round(float(cc[k]), 4)))
            cur, start = [], None
print(f'   {runs} runs tested; {len(hits)} above 0.97 (sheet, column, first row, length, stream, offset, r):')
for h in hits:
    print('  ', h)
sheets = sorted({h[0] for h in hits})
print(f'   sheets with any hit: {sheets}')
print(f'   hits outside Fig. 3e and Fig. s11: {[h for h in hits if h[0] not in ("Fig. 3e", "Fig. s11")]}')

print('\nB. Supplementary Data 3, sheet "E.coli experimental flux"')
w7 = openpyxl.load_workbook(SRC / '41467_2023_41392_MOESM7_ESM.xlsx', data_only=True)['E.coli experimental flux']
head = [c.value for c in w7[1]][2:]
fig = next(csv.reader(open(HERE.parent / 'fig_3e_decrem.csv')))[1:]
print(f'   column names equal Fig. 3e columns, in order: {head == fig}; reactions (rows below the header): {w7.max_row - 1}; Fig. 3e rows per column: 31')

print('\nC. Supplementary Data 8, sheet "1030 mutant genes" against Fig. s11 "growth rate"')
w12 = openpyxl.load_workbook(SRC / '41467_2023_41392_MOESM12_ESM.xlsx', data_only=True)['1030 mutant genes']
g8 = [r[1] for r in w12.iter_rows(min_row=3, values_only=True) if r[1] is not None]
s11 = [r[0] for r in openpyxl.load_workbook(SRC / '41467_2023_41392_MOESM13_ESM.xlsx', data_only=True)['Fig. s11'].iter_rows(min_row=2, values_only=True) if r[0] is not None]
print(f'   Supplementary Data 8: {len(g8)} genes; Fig. s11: {len(s11)} rows; Fig. s11 equals the first {len(s11)} Supplementary Data 8 growth rates: {list(map(float, g8[:len(s11)])) == list(map(float, s11))}')
print(f'   the 1,030th growth rate in Supplementary Data 8 (not in Fig. s11): {g8[-1]}')
