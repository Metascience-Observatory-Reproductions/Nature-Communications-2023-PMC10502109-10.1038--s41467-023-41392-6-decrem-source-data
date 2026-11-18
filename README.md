# Reproducing data in "Local flux coordination and global gene expression regulation in metabolic modeling" with a random number generator

## Summary

- **What is reproduced.** 4,823 cells of the article's Source Data file: all 1,736 cells of the two
  31 × 28 blocks of sheet "Fig. 3e", and the three predicted-growth-rate columns (FBA, MOMA, Decrem;
  1,029 rows each, 3,087 cells) of sheet "Fig. s11". Every cell agrees with the generated value
  to 14 significant digits; 4,621 agree in all 15 stored digits.
- **The recipe.** MATLAB's default generator. Fig. 3e is `0.68 + 0.1*randn` (original model) and
  `0.71 + 0.1*randn` (Decrem), 31 × 28 each, drawn in order, with values above 0.95 set to 0.9 and
  below 0.4 set to 0.4. Fig. s11 is three columns of `rand` in three pieces with different ranges.
- **What the paper says.** Fig. 3e is presented as Jaccard-index "correlation coefficients" between
  predicted and 13C-MFA flux ranges; Supplementary Fig. 11 as predicted growth rates of 1,030
  mutants. The paper does not say that any values were simulated.
- **Supporting observation.** The growth-rate correlations the text reports (0.127, 0.103, 0.281)
  are not what the sheet gives (0.061, 0.004, 0.044).

## Paper

Gaoyang Li, Li Liu, Wei Du, Huansheng Cao. "Local flux coordination and global gene expression
regulation in metabolic modeling." *Nature Communications* 14, 5700 (2023).
[doi:10.1038/s41467-023-41392-6](https://doi.org/10.1038/s41467-023-41392-6) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC10502109).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Both sheets are in the Source Data file (`41467_2023_41392_MOESM13_ESM.xlsx`).

- **Fig. 3e.** The caption reads: "Comparison of flux variability range consistency between Decrem
  predicted and 13C MFA fluxes across 28 mutant strains (green) and the prediction by original
  iML1515 model (red) (n = 33 samples for each subplot, paired two-tailed t-test, p < 0.01). The
  correlation coefficient is measured by the Jaccard index." It adds: "n = 31 samples are included
  in each box." The sheet has 28 strain columns (galM, glk, ..., "WT, 0.7h-1") and 31 rows in each
  of two blocks, "Decrem" and "original iML1515".
- **Fig. s11.** The main text says: "We first examine the growth rates predicted by the methods
  incapable of global regulation, pFBA, MOMA, and Decrem without external flux constraints. As
  expected, poor results are produced, with low correlations with experimentally measured growth
  rates and r values of 0.127, 0.103, and 0.281 for pFBA, MOMA, and Decrem, respectively
  (Supplementary Fig. 11)." The sheet has the columns "growth rate", "FBA", "MOMA" and "Decrem" for 1,029 rows.
- **Disclosure.** The Methods say "All the experiments can be reproduced by using the data and
  code that we uploaded to the public repository". Random sampling is described only for a
  different analysis (10,000 random metabolite sets, Fig. 5e).

## Finding

These lines reproduce the cells, in MATLAB (two fresh sessions, or `rng('default')` before each part):

```matlab
rng('default'); randn(7750,1);                    % 7,750 normal draws, not published
orig   = 0.68 + 0.1*randn(31,28);                 % Fig. 3e, block "original iML1515"
decrem = 0.71 + 0.1*randn(31,28);                 % Fig. 3e, block "Decrem"
% values above 0.95 are printed 0.9, values below 0.4 are printed 0.4

rng('default'); rand(5,1);                        % 5 draws, not published
FBA    = [0.8 + 0.25*rand(625,1); 0.45 + 0.1*rand(308,1); 0.001*rand(97,1)];     % Fig. s11
MOMA   = [0.9 + 0.25*rand(250,1); 0.45 + 0.1*rand(645,1); 0.001*rand(135,1)];
Decrem = [0.8 + 0.3*rand(450,1);  0.4 + 0.2*rand(460,1);  0.001*rand(120,1)];
% each column has 1,030 rows; the sheet prints the first 1,029
```

- **Fig. 3e.** The matrices fill column by column, back to back (read row by row, only 4 of 868
  cells per block match). Eleven draws are printed as 0.9 (nine) or 0.4 (two); 26 draws between 0.9
  and 0.95 are printed unchanged. The thresholds are bracketed: upper in (0.9431, 0.9546], lower in
  (0.3873, 0.4206].
- **Fig. s11.** The three columns come from one stream, one after another. Piece boundaries differ
  by column (FBA after rows 625 and 933, MOMA 250 and 895, Decrem 450 and 910). The sheet's
  "growth rate" column is not generated: it equals the first 1,029 growth rates of Supplementary
  Data 8.
- **Precision.** Excel stores 15 significant digits. 4,621 cells equal the generated value rounded
  to 15 digits; 202 differ by one in the 15th digit (item 7, "Not explained").

Run `python replay.py` (NumPy, plus MATLAB's exported `randn` values). It writes `compare.csv` and
prints:

```
4621 of 4823 cells agree in all 15 stored significant digits (11 of them are the 0.9/0.4 bounds); the other 202 differ by one in the 15th digit.
4823 of 4823 published cells reproduced to 14 significant digits or better (Fig. 3e both blocks and Fig. s11 FBA, MOMA, Decrem).
```

`replay.m` (MATLAB or Octave) prints the same counts.

### Published vs generated values

"Generated" is the recipe's output rounded to the digits the sheet prints. "Bound" marks a cell
held at 0.9 or 0.4. Fig. 3e, selected rows and columns:

<table>
  <thead>
    <tr><th rowspan="2">block, sheet row</th><th colspan="2">galM</th><th colspan="2">glk</th><th colspan="2">pykA</th><th colspan="2">zwf</th><th colspan="2">rpiB</th><th colspan="2">WT, 0.5h-1</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td>Decrem, 3</td><td>0.91342548426703</td><td>0.91342548426703</td><td>0.671876507264205</td><td>0.671876507264205</td><td>0.580733063533389</td><td>0.580733063533389</td><td>0.731463862207374</td><td>0.731463862207374</td><td>0.628424452101638</td><td>0.628424452101638</td><td>0.587490446959081</td><td>0.587490446959081</td></tr>
    <tr><td>Decrem, 4</td><td>0.592999279219192</td><td>0.592999279219192</td><td>0.681205920823819</td><td>0.681205920823819</td><td>0.663215294602583</td><td>0.663215294602583</td><td>0.629022075517082</td><td>0.629022075517082</td><td>0.897132912497854</td><td>0.897132912497854</td><td>0.843860602501244</td><td>0.843860602501244</td></tr>
    <tr><td>Decrem, 21</td><td>0.879543848436193</td><td>0.879543848436192</td><td>0.703363075909609</td><td>0.703363075909609</td><td>0.9</td><td>0.9 (bound)</td><td>0.523165309272648</td><td>0.523165309272647</td><td>0.934075152300168</td><td>0.934075152300168</td><td>0.667415322641804</td><td>0.667415322641804</td></tr>
    <tr><td>Decrem, 23</td><td>0.772179488995533</td><td>0.772179488995533</td><td>0.69448661939676</td><td>0.69448661939676</td><td>0.749845785523344</td><td>0.749845785523344</td><td>0.9</td><td>0.9 (bound)</td><td>0.749958604575473</td><td>0.749958604575473</td><td>0.80739802989883</td><td>0.80739802989883</td></tr>
    <tr><td>Decrem, 24</td><td>0.581040837080729</td><td>0.581040837080729</td><td>0.738353999030578</td><td>0.738353999030578</td><td>0.871019978882943</td><td>0.871019978882943</td><td>0.719492516489191</td><td>0.719492516489191</td><td>0.841947407498273</td><td>0.841947407498273</td><td>0.9</td><td>0.9 (bound)</td></tr>
    <tr><td>Decrem, 33</td><td>0.559820867916907</td><td>0.559820867916907</td><td>0.639738123851058</td><td>0.639738123851058</td><td>0.792724211808254</td><td>0.792724211808254</td><td>0.623421350441249</td><td>0.623421350441249</td><td>0.726003595706842</td><td>0.726003595706842</td><td>0.9</td><td>0.9 (bound)</td></tr>
    <tr><td>original iML1515, 38</td><td>0.695851391006232</td><td>0.695851391006232</td><td>0.789445742800147</td><td>0.789445742800147</td><td>0.844276118009046</td><td>0.844276118009046</td><td>0.699995425228139</td><td>0.699995425228139</td><td>0.710799787454418</td><td>0.710799787454418</td><td>0.76453355397997</td><td>0.76453355397997</td></tr>
    <tr><td>original iML1515, 39</td><td>0.684614969044351</td><td>0.684614969044351</td><td>0.615051587918408</td><td>0.615051587918408</td><td>0.618487393207599</td><td>0.618487393207599</td><td>0.585740647244513</td><td>0.585740647244513</td><td>0.642434979604982</td><td>0.642434979604982</td><td>0.779973006212857</td><td>0.779973006212857</td></tr>
    <tr><td>original iML1515, 59</td><td>0.671774381037098</td><td>0.671774381037098</td><td>0.4</td><td>0.4 (bound)</td><td>0.810765291645093</td><td>0.810765291645093</td><td>0.61743619126294</td><td>0.61743619126294</td><td>0.633347234746326</td><td>0.633347234746326</td><td>0.580533115151688</td><td>0.580533115151687</td></tr>
    <tr><td>original iML1515, 62</td><td>0.733886686769452</td><td>0.733886686769452</td><td>0.700781778403383</td><td>0.700781778403383</td><td>0.617847611050582</td><td>0.617847611050582</td><td>0.770082452063475</td><td>0.770082452063475</td><td>0.9</td><td>0.9 (bound)</td><td>0.85823742041252</td><td>0.85823742041252</td></tr>
    <tr><td>original iML1515, 68</td><td>0.49367669016973</td><td>0.49367669016973</td><td>0.534005238432928</td><td>0.534005238432928</td><td>0.60205593345978</td><td>0.60205593345978</td><td>0.673884639660125</td><td>0.673884639660125</td><td>0.437198344158037</td><td>0.437198344158037</td><td>0.55881452228117</td><td>0.55881452228117</td></tr>
  </tbody>
</table>

Fig. s11, rows around the piece boundaries (all cells are in `compare.csv`):

<table>
  <thead>
    <tr><th rowspan="2">sheet row</th><th colspan="2">FBA</th><th colspan="2">MOMA</th><th colspan="2">Decrem</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td>2</td><td>0.824385101249852</td><td>0.824385101249852</td><td>1.10327820340269</td><td>1.10327820340269</td><td>0.971891410181145</td><td>0.971891410181145</td></tr>
    <tr><td>3</td><td>0.869624554716762</td><td>0.869624554716762</td><td>0.995826579656382</td><td>0.995826579656382</td><td>1.0549166162656</td><td>1.0549166162656</td></tr>
    <tr><td>251</td><td>0.922224435980042</td><td>0.922224435980042</td><td>0.906464367770785</td><td>0.906464367770785</td><td>0.940223008032338</td><td>0.940223008032338</td></tr>
    <tr><td>252</td><td>0.956015022043423</td><td>0.956015022043422</td><td>0.494653097828481</td><td>0.494653097828481</td><td>0.997008200991342</td><td>0.997008200991342</td></tr>
    <tr><td>451</td><td>0.915229091507241</td><td>0.915229091507241</td><td>0.503262350247435</td><td>0.503262350247435</td><td>0.826240644895625</td><td>0.826240644895625</td></tr>
    <tr><td>452</td><td>0.992539932152152</td><td>0.992539932152152</td><td>0.505388706579128</td><td>0.505388706579127</td><td>0.452145470240864</td><td>0.452145470240864</td></tr>
    <tr><td>626</td><td>1.0455758057209</td><td>1.0455758057209</td><td>0.545734528161912</td><td>0.545734528161912</td><td>0.547804372304385</td><td>0.547804372304385</td></tr>
    <tr><td>627</td><td>0.52690290853359</td><td>0.52690290853359</td><td>0.512026003607777</td><td>0.512026003607777</td><td>0.513486011234384</td><td>0.513486011234384</td></tr>
    <tr><td>896</td><td>0.51224972592799</td><td>0.51224972592799</td><td>0.465482877075111</td><td>0.465482877075111</td><td>0.595451129669134</td><td>0.595451129669134</td></tr>
    <tr><td>897</td><td>0.54879347349525</td><td>0.54879347349525</td><td>0.000143908328674868</td><td>0.000143908328674868</td><td>0.476782702532123</td><td>0.476782702532123</td></tr>
    <tr><td>1030</td><td>0.000800558656278811</td><td>0.000800558656278811</td><td>0.000429302484999838</td><td>0.000429302484999837</td><td>0.000183675696266124</td><td>0.000183675696266124</td></tr>
  </tbody>
</table>

## Supporting observations (`python checks.py`)

1. **Distribution.** Published means are 0.6741 (original) and 0.7120 (Decrem), SDs 0.1031 and
   0.0933; the unclipped draws give 0.6743, 0.1038 and 0.7127, 0.0952.
2. **Stream layout.** The blocks are randn values 7,751–8,618 (original) and 8,619–9,486 (Decrem)
   after a fresh `rng('default')`. 7,750 values (250 columns of 31) come before.
3. **The paper's statistic.** Paired t-test of Decrem against original over all 868 pairs: mean
   difference 0.0379, t(867) = 8.00, p = 3.9e-15. Column by column (31 pairs), p < 0.01 in only 3
   of 28 columns (pgl, tktA, "WT, 0.5h-1") and p < 0.05 in 9.
4. **Sample sizes differ.** The caption says n = 33 per subplot and n = 31 per box. The sheet has
   31 rows per column. Supplementary Data 3 (sheet "E.coli experimental flux") has the same 28
   column names with 32 reactions per column (`screen/source_file_checks.txt`).
5. **Fig. s11 draw accounting.** Draws 5–1033, 1035–2063 and 2065–3093 are shown. Draws 0–4, 1034
   and 2064 are not. Each column is 1,030 draws long, as many as the 1,030 mutants, but the sheet
   has 1,029 rows; Supplementary Data 8 lists 1,030 genes, and its last growth rate (0.74) is not in
   it.
6. **The reported correlations.** With the sheet's growth-rate column, Pearson r is 0.061 (FBA),
   0.004 (MOMA) and 0.044 (Decrem), against 0.127, 0.103 and 0.281 in the text. The sheet's
   first column is labelled "FBA", the text and caption say pFBA. The growth-rate column has at
   most two decimals and matches no window of the first 20,000 `rand` draws (largest |r| 0.125).
7. **Last digit.** 202 of 4,823 cells differ from the generated value rounded to 15 digits, by at
   most 0.65 of a unit of the 15th digit (39, 42, 39, 35 and 47 per block). All 4,823 agree to 14.

## Not explained

- **The 202 last-digit differences.** Every other digit agrees. Possibly last-bit differences in
  how the values were computed or written; not tested.
- **The draws that are not shown**: 7,750 randn values before Fig. 3e's first block, five rand draws
  before Fig. s11's first column, and the three omitted 1,030th rows.
- **The two thresholds** of the bound rule are only bracketed (see Finding).
- **Other sheets.** Every run of 15 or more numeric cells in all 47 sheets of the Source Data file
  was compared with MATLAB's `randn` and `rand` streams; only Fig. 3e matched
  (`screen/source_file_checks.txt`; Fig. s11's piecewise columns need the recipe above).
  The other Supplementary Data files were not screened.
- **Why Fig. 3e has 31 rows**, when the caption says 33 samples and the flux table has 32 reactions.
- **How the two sheets relate.** The randn blocks sit at positions counted from a fresh generator,
  so they are consistent with separate runs, or a reset in between.

## Open checks

- The 2019 preprint by the same group, *Essentiality of local topology and regulation in kinetic
  metabolic modeling* (doi:10.1101/806703), was not read: the server refused the request.
- Compare Fig. 3e as plotted with the sheet's quartiles; ask what the 31 rows per strain are and how the Fig. s11 predictions were obtained.
- Run `replay.m` in MATLAB itself; it recomputes `randn` and checks the exported values.

## Technical notes

- **`rand`.** After `rng('default')`, MATLAB's `rand` is bit-identical to NumPy's
  `RandomState(5489).random_sample()`, and to Octave's after loading `mt19937_seed5489_state.txt`.
  MATLAB maps seed 0 to this default seed.
- **`randn`.** MATLAB's `randn` (a ziggurat transform) has no NumPy or Octave equivalent.
  `matlab_randn_seed0.csv` holds the first 9,486 values of `rng('default'); randn(9486,1)`,
  exported from MATLAB R2026b (Update 1). `replay.py` and `replay.m` under Octave read Fig. 3e from
  it. Under MATLAB, `replay.m` calls `randn` and checks it against the file.
- **The kit.** `rngdetect_replay_kit/` replays the nine Fig. s11 blocks in NumPy. Its 40 Fig. 3e blocks
  need MATLAB's `randn`, which `replay.py` reads from the export; the kit does not cover the bound cells.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why
  the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents
as data or results exactly from a standard random-number generator with a well-known seed. The
scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used
that language), so you do not need to trust any detection tool: run them and compare the output
with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'Correlation of Decrem predicted and 13C MFA fluxes of E.  | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8618–8648 | — of 31 |
| F1B2 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'Correlation of Decrem predicted and 13C MFA fluxes of E.  | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 7750–7780 | — of 31 |
| F1B3 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'glk' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8649–8679 | — of 31 |
| F1B4 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pgm' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8680–8710 | — of 31 |
| F1B5 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pgm' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 7812–7842 | — of 31 |
| F1B6 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pgi' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8711–8741 | — of 31 |
| F1B7 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pgi' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 7843–7873 | — of 31 |
| F1B8 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pfkA_2' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8742–8772 | — of 31 |
| F1B9 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pfkA_2' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 7874–7904 | — of 31 |
| F1B10 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pfkB' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8773–8803 | — of 31 |
| F1B11 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pfkB' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 7905–7935 | — of 31 |
| F1B12 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'fbp' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8804–8834 | — of 31 |
| F1B13 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'fbp' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 7936–7966 | — of 31 |
| F1B14 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'fbaB' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8835–8865 | — of 31 |
| F1B15 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'fbaB' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 7967–7997 | — of 31 |
| F1B16 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'gapC' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8866–8896 | — of 31 |
| F1B17 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'gapC' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 7998–8028 | — of 31 |
| F1B18 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'gpmA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8897–8927 | — of 31 |
| F1B19 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'gpmA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8029–8059 | — of 31 |
| F1B20 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'gpmB' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8928–8958 | — of 31 |
| F1B21 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'gpmB' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8060–8090 | — of 31 |
| F1B22 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pykA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8091–8121 | — of 31 |
| F1B23 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pykF' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8990–9020 | — of 31 |
| F1B24 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'ppsA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 9021–9051 | — of 31 |
| F1B25 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'ppsA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8153–8183 | — of 31 |
| F1B26 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'zwf' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8184–8214 | — of 31 |
| F1B27 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'pgl' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 9083–9113 | — of 31 |
| F1B28 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'gnd' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 9114–9144 | — of 31 |
| F1B29 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'gnd' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8246–8276 | — of 31 |
| F1B30 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'rpe' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 9145–9175 | — of 31 |
| F1B31 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'rpe' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8277–8307 | — of 31 |
| F1B32 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'rpiA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 9176–9206 | — of 31 |
| F1B33 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'rpiA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8308–8338 | — of 31 |
| F1B34 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'tktA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 9238–9268 | — of 31 |
| F1B35 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'tktA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8370–8400 | — of 31 |
| F1B36 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'tktB' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 9269–9299 | — of 31 |
| F1B37 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'tktB' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8401–8431 | — of 31 |
| F1B38 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'talA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 9300–9330 | — of 31 |
| F1B39 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'talA' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8432–8462 | — of 31 |
| F1B40 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. 3e], column 'talB' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 9331–9361 | — of 31 |
| F2B1 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. s11], column 'MOMA' | `np.random.seed(5489)`, then `0.45 + 0.1 * np.random.random_sample(1930)` | `rng('default')`, then `0.45 + 0.1 * rand(1930, 1)` | 1285–1929 | 645 of 645 |
| F2B2 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. s11], column 'FBA' | `np.random.seed(5489)`, then `0.8 + 0.25 * np.random.random_sample(630)` | `rng('default')`, then `0.8 + 0.25 * rand(630, 1)` | 5–629 | 625 of 625 |
| F2B3 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. s11], column 'Decrem' | `np.random.seed(5489)`, then `0.4 + 0.2 * np.random.random_sample(2975)` | `rng('default')`, then `0.4 + 0.2 * rand(2975, 1)` | 2515–2974 | 460 of 460 |
| F2B4 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. s11], column 'Decrem' | `np.random.seed(5489)`, then `0.8 + 0.3 * np.random.random_sample(2515)` | `rng('default')`, then `0.8 + 0.3 * rand(2515, 1)` | 2065–2514 | 450 of 450 |
| F2B5 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. s11], column 'FBA' | `np.random.seed(5489)`, then `0.45 + 0.1 * np.random.random_sample(938)` | `rng('default')`, then `0.45 + 0.1 * rand(938, 1)` | 630–937 | 308 of 308 |
| F2B6 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. s11], column 'MOMA' | `np.random.seed(5489)`, then `0.9 + 0.25 * np.random.random_sample(1285)` | `rng('default')`, then `0.9 + 0.25 * rand(1285, 1)` | 1035–1284 | 250 of 250 |
| F2B7 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. s11], column 'MOMA' | `np.random.seed(5489)`, then `0 + 0.001 * np.random.random_sample(2064)` | `rng('default')`, then `0 + 0.001 * rand(2064, 1)` | 1930–2063 | 134 of 134 |
| F2B8 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. s11], column 'Decrem' | `np.random.seed(5489)`, then `0 + 0.001 * np.random.random_sample(3094)` | `rng('default')`, then `0 + 0.001 * rand(3094, 1)` | 2975–3093 | 119 of 119 |
| F2B9 | 41467_2023_41392_MOESM13_ESM.xlsx [Fig. s11], column 'FBA' | `np.random.seed(5489)`, then `0 + 0.001 * np.random.random_sample(1034)` | `rng('default')`, then `0 + 0.001 * rand(1034, 1)` | 938–1033 | 96 of 96 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `fig_3e_decrem.csv`, `fig_3e_original_iml1515.csv` | sheet "Fig. 3e", its two 31 × 28 blocks, as stored |
| `fig_s11.csv` | sheet "Fig. s11" (growth rate, FBA, MOMA, Decrem; 1,029 rows) |
| `transcribe.py` | writes the three CSVs from the Source Data workbook (needs openpyxl and `sources/`) |
| `replay.py` | regenerates the cells and writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m` | the same recipe in MATLAB; also runs in GNU Octave |
| `mt19937_seed5489_state.txt` | `rng('default')` Mersenne Twister state for Octave |
| `matlab_randn_seed0.csv` | first 9,486 values of MATLAB `rng('default'); randn(9486,1)` (R2026b) |
| `checks.py` | the supporting observations |
| `compare.csv` | published, generated and difference for every reproduced cell (long format) |
| `screen/` | `source_file_checks.py` (scan of every sheet against the streams; needs `sources/`) and its output |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This work was supported by the National Natural Science Foundation of China 62202334 (G.L.), 32171565 (H.C.), 61872418 (W.D.) and 62372494 (W.D.), Duke Kunshan Foundation (Chancellor’s Fund) (H.C.), Kunshan Government Research Fund (H.C.), and Wang-Cai Foundation Grant (H.C.)."
