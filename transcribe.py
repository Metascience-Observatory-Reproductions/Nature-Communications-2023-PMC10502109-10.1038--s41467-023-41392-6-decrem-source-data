"""Transcribe the two sheets of the article's Source Data file into CSV, as stored.

Needs openpyxl and the file `sources/41467_2023_41392_MOESM13_ESM.xlsx` (Source Data of Li et
al. 2023, Nat. Commun. 14:5700; open access, downloadable from the article's Supplementary
information on nature.com or from the PMC Open Access bucket). The CSVs it writes are already
in the repository; the other scripts do not need openpyxl or the workbook.

    fig_3e_decrem.csv, fig_3e_original_iml1515.csv   sheet 'Fig. 3e', its two blocks of 31 x 28 cells
    fig_s11.csv                                      sheet 'Fig. s11', 1,029 rows x 4 columns

Values are written with repr(float), the shortest text that gives the stored double back.
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
wb = openpyxl.load_workbook(HERE / 'sources' / '41467_2023_41392_MOESM13_ESM.xlsx', data_only=True)


def write(name, header, rows):
    with open(HERE / name, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f'{name}: {len(rows)} rows x {len(header)} columns')


ws = wb['Fig. 3e']
for name, title_row in (('fig_3e_decrem.csv', 1), ('fig_3e_original_iml1515.csv', 36)):
    print(ws.cell(row=title_row, column=1).value)
    head = [ws.cell(row=title_row + 1, column=c).value for c in range(1, 29)]
    rows = []
    for r in range(title_row + 2, title_row + 33):
        vals = [ws.cell(row=r, column=c).value for c in range(1, 29)]
        assert all(isinstance(v, float) for v in vals), (r, vals)
        rows.append([r] + [repr(v) for v in vals])
    write(name, ['sheet_row'] + head, rows)

ws = wb['Fig. s11']
head = [ws.cell(row=1, column=c).value for c in range(1, 5)]
rows = []
for r in range(2, ws.max_row + 1):
    vals = [ws.cell(row=r, column=c).value for c in range(1, 5)]
    assert all(isinstance(v, (int, float)) for v in vals), (r, vals)
    rows.append([r] + [repr(float(v)) for v in vals])
write('fig_s11.csv', ['sheet_row'] + head, rows)
