"""Consistency checks for the Source Data sheets 'Fig. 3e' and 'Fig. s11' of Li, Liu, Du & Cao
(2023), Nat. Commun. 14:5700 (NumPy and SciPy; reads only the CSVs in this folder).

1. Fig. 3e: the two blocks against the recipe's normal distributions, and the bounds.
2. Fig. 3e: stream layout (column order, position of the blocks).
3. Fig. 3e: the paper's own statistic (paired t-test) recomputed from the two blocks.
4. Fig. s11: how the three columns are built from the stream, and which draws are not shown.
5. Fig. s11: the correlations the text reports, recomputed from the sheet; the growth-rate column.
6. The 15th significant digit: how many cells differ from the generated value rounded to 15 digits.
"""
import csv
import math
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent


def read(name):
    with open(HERE / name, newline='', encoding='utf-8') as f:
        r = csv.reader(f)
        head = next(r)
        return head, [[float(x) for x in row] for row in r]


h3, dec = read('fig_3e_decrem.csv')
_, org = read('fig_3e_original_iml1515.csv')
D, O = np.array(dec)[:, 1:], np.array(org)[:, 1:]            # 31 rows x 28 columns
cols = h3[1:]
cmp_rows = list(csv.DictReader(open(HERE / 'compare.csv', newline='', encoding='utf-8')))
randn = np.array([float(r['randn']) for r in csv.DictReader(open(HERE / 'matlab_randn_seed0.csv', encoding='utf-8'))])

print('1. Fig. 3e against the recipe (mean + 0.1 * standard normal, then bounds)')
for name, B, mean, start in (('original iML1515', O, 0.68, 7750), ('Decrem', D, 0.71, 8618)):
    raw = mean + 0.1 * randn[start:start + 868].reshape(28, 31).T
    print(f'   {name:17s} published mean {B.mean():.4f}, SD {B.std(ddof=1):.4f}, range {B.min():.4f}-{B.max():.4f};'
          f' unclipped draws mean {raw.mean():.4f}, SD {raw.std(ddof=1):.4f}')
clip = [r for r in cmp_rows if r['generated_before_clip']]
up = [float(r['generated_before_clip']) for r in clip if float(r['generated']) == 0.9]
lo = [float(r['generated_before_clip']) for r in clip if float(r['generated']) == 0.4]
unc = np.array([float(r['generated']) for r in cmp_rows if r['sheet'] == 'Fig. 3e' and not r['generated_before_clip']])
print(f'   {len(clip)} of {len(D.ravel()) + len(O.ravel())} cells are bound values: {len(up)} printed 0.9 (draws {min(up):.4f}-{max(up):.4f}) '
      f'and {len(lo)} printed 0.4 (draws {min(lo):.4f}, {max(lo):.4f}).')
print(f'   Largest draw printed unchanged: {unc.max():.4f}; smallest: {unc.min():.4f}. So the upper threshold lies in '
      f'({unc.max():.4f}, {min(up):.4f}] and the lower one in ({max(lo):.4f}, {unc.min():.4f}].')
print(f'   {int((unc > 0.9).sum())} draws between 0.9 and the upper threshold are printed unchanged (largest printed value {max(D.max(), O.max()):.4f}).')

print('\n2. Fig. 3e stream layout')
for name, B, mean, start in (('original iML1515', O, 0.68, 7750), ('Decrem', D, 0.71, 8618)):
    col = mean + 0.1 * randn[start:start + 868].reshape(28, 31).T
    row = mean + 0.1 * randn[start:start + 868].reshape(31, 28)
    ok = lambda g: int((np.abs(np.where(g > 0.95, 0.9, np.where(g < 0.4, 0.4, g)) - B) < 1e-12).sum())
    print(f'   {name:17s} column by column (MATLAB order): {ok(col)} of 868 cells equal; row by row: {ok(row)} of 868')
print('   Blocks: randn values 7751-8618 (original), 8619-9486 (Decrem), 1-based, back to back, 28 columns x 31 rows each.')
print(f'   7,750 values come before the first block ({7750 / 31:.0f} columns of 31); none of them is in this sheet.')

print('\n3. Fig. 3e statistic: paired two-tailed t-test, Decrem vs original (caption: n = 33, p < 0.01)')
diff = D - O
t_all = stats.ttest_rel(D.ravel(), O.ravel())
print(f'   all 868 pairs, column by column: mean difference {diff.mean():.4f}, t({diff.size - 1}) = {t_all.statistic:.2f}, p = {t_all.pvalue:.2g}')
pcol = np.array([stats.ttest_rel(D[:, j], O[:, j]).pvalue for j in range(28)])
print(f'   per column (31 pairs): p < 0.01 in {int((pcol < 0.01).sum())} of 28 columns, p < 0.05 in {int((pcol < 0.05).sum())}; '
      f'columns with Decrem mean below original mean: {int((D.mean(0) < O.mean(0)).sum())}')
big = [cols[j] for j in range(28) if pcol[j] < 0.01]
print(f'   columns with p < 0.01: {", ".join(big) if big else "none"}')
print(f'   rows per column: {D.shape[0]} (the caption says n = 33 samples for each subplot, and n = 31 samples in each box)')

hs, s11 = read('fig_s11.csv')
S = np.array(s11)
g, fba, moma, dec_ = S[:, 1], S[:, 2], S[:, 3], S[:, 4]
print('\n4. Fig. s11 stream layout (draws 0-based, after rng default)')
pieces = {'FBA': (5, [625, 308, 97], [(0.8, 0.25), (0.45, 0.1), (0.0, 0.001)]),
          'MOMA': (1035, [250, 645, 135], [(0.9, 0.25), (0.45, 0.1), (0.0, 0.001)]),
          'Decrem': (2065, [450, 460, 120], [(0.8, 0.3), (0.4, 0.2), (0.0, 0.001)])}
for name, (start, n, par) in pieces.items():
    p, r0, txt = start, 0, []
    for k, (cnt, (a, b)) in enumerate(zip(n, par)):
        last = min(r0 + cnt, 1029)
        txt.append(f'rows {r0 + 1}-{last} (sheet rows {r0 + 2}-{last + 1}): {a} + {b} * rand, draws {p}-{p + (last - r0) - 1}')
        p += cnt
        r0 += cnt
    print(f'   {name}: ' + '; '.join(txt))
used = np.zeros(3094, bool)
for name, (start, n, par) in pieces.items():
    used[start:start + 1029] = True
used[1035:1035 + 1029] = True
print(f'   Draws 0-3093 not shown in the sheet: {[int(i) for i in np.flatnonzero(~used)]}. Each column is 1,030 draws long; the sheet has 1,029 rows.')
print('   Pieces per column sum to 1,030 rows (625+308+97, 250+645+135, 450+460+120); the sheet stops one row short.')
cm = {}
for name in ('FBA', 'MOMA', 'Decrem'):
    j = hs.index(name)
    cm[name] = S[:, j]
print('   Column means by piece (published): ' + '; '.join(
    f'{n}: ' + ', '.join(f'{cm[n][a:b].mean():.4f}' for a, b in zip(np.cumsum([0] + pieces[n][1][:-1]), np.minimum(np.cumsum(pieces[n][1]), 1029)))
    for n in pieces))

print('\n5. Fig. s11 correlations with the growth-rate column (text: r = 0.127 pFBA, 0.103 MOMA, 0.281 Decrem)')
for name in ('FBA', 'MOMA', 'Decrem'):
    r = stats.pearsonr(g, cm[name])
    print(f'   {name}: Pearson r = {r[0]:.3f} (p = {r[1]:.2g}), Spearman rho = {stats.spearmanr(g, cm[name])[0]:.3f}')
print(f'   growth rate: {len(g)} values, {g.min():.2f}-{g.max():.2f}, mean {g.mean():.4f}, all with at most two decimals: '
      f'{bool(np.all(np.abs(g * 100 - np.round(g * 100)) < 1e-9))}')
u = np.random.RandomState(5489).random_sample(20000)
x = (g - g.mean()) / g.std()
num = np.fft.irfft(np.fft.rfft(u, 1 << 15) * np.conj(np.fft.rfft(x, 1 << 15)), 1 << 15)[:len(u) - len(g) + 1]
cs, cs2 = np.cumsum(np.r_[0, u]), np.cumsum(np.r_[0, u ** 2])
n = len(g)
var = (cs2[n:] - cs2[:-n]) / n - ((cs[n:] - cs[:-n]) / n) ** 2
rr = np.abs(num / n / np.sqrt(var))
print(f'   largest |r| of the growth-rate column with any 1,029-draw window of the first 20,000 rand draws: {rr.max():.3f} (at draw {int(rr.argmax())})')

print('\n6. Last stored digit (Excel keeps 15 significant digits)')
tot, off, big, by = 0, 0, 0.0, {}
for r in cmp_rows:
    pub, gen = float(r['published']), float(r['generated'])
    unit = 10.0 ** (math.floor(math.log10(abs(pub))) - 14)
    tot += 1
    if float(f'{gen:.14e}') != pub:
        off += 1
        big = max(big, abs(pub - gen) / unit)
        by[(r['sheet'], r['block'])] = by.get((r['sheet'], r['block']), 0) + 1
print(f'   {tot - off} of {tot} cells equal the generated value rounded to 15 significant digits (the 11 bound cells included);')
print(f'   {off} differ in the 15th digit by one unit; the largest |published - generated| is {big:.2f} units of that digit.')
print('   By block: ' + '; '.join(f'{k[0]} {k[1]}: {v}' for k, v in by.items()))
