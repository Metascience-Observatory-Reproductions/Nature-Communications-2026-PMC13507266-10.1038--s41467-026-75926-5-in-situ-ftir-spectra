# Reproducing data in "Single-atom-engineered perovskite enables near-theoretical-rate hydroxyl radical electrogeneration" with a random number generator

**Summary**

- All 28,140 absorbance values of the in situ FTIR spectra of the PSFZ + PSFM physical mixture in the Source Data file (Fig. 3h: 13,140 cells; Supplementary Fig. 28: 15,000 cells), and their 1,000-point wavenumber axis, are reproduced exactly by a short NumPy program seeded with `np.random.seed(7)`.
- The recipe: 15 spectra, one per potential; each is three Lorentzian bands (1238, 1388 and 1422 cm⁻¹) whose heights follow logistic functions of the potential, plus a sine baseline `0.005 sin((ν − 1150)/100)`, plus `np.random.normal(0, 0.004, 1000)`, rounded to 5 decimals.
- The paper presents these spectra as in situ FTIR measurements: "Presented are the potential-dependent in situ FTIR contour plots of g PSFZM and the h PSFZ + PSFM physical mixture, acquired in an O2-saturated electrolyte." (Fig. 3 caption). It does not say that any spectrum was simulated.
- The two sheets hold the same numbers with opposite potential labels (the column Fig. 3h labels 0.7 V is the one Fig. S28 labels 0 V). The published Fig. 3h map follows the file's columns under Fig. 3h's labels.
- The physical-mixture spectra were added during peer review, in answer to Reviewers 1 and 3. Separately, the 18 DEMS traces of Fig. 3m–o contain NumPy `default_rng` draws (seeds 7, 11 and 23) but are not reproduced here.

## Paper

Yaobin Wang, Chaoyue Xie, Ruiqing Zhao, Zhiyuan Su, Hongmei Li, Hang Zhang, Bo Li, Changhui Zhou, Yongyang Chen, Zeyu Du, Jinhua Li, Yunfei Bu, Jing Bai, Baoxue Zhou, Emiliano Cortés, Min Liu. "Single-atom-engineered perovskite enables near-theoretical-rate hydroxyl radical electrogeneration." *Nature Communications* 17, 9026 (2026). DOI: [10.1038/s41467-026-75926-5](https://doi.org/10.1038/s41467-026-75926-5). Europe PMC: [PMC13507266](https://europepmc.org/article/PMC/PMC13507266).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the Source Data file `41467_2026_75926_MOESM6_ESM.xlsx` from the article page ([doi.org/10.1038/s41467-026-75926-5](https://doi.org/10.1038/s41467-026-75926-5), "Source data") or from Europe PMC ([PMC13507266](https://europepmc.org/article/PMC/PMC13507266), supplementary files). Open sheet `Figure S28`: wavenumbers in A4:A1003, absorbance in B4:P1003 (headers "0 V" … "0.7 V" in row 2). Then sheet `Figure 3`, block "Figure 3h": wavenumbers in CP4:CP1003, absorbance in CQ4:DE879 (headers 0.7 … 0 in row 2). `source_data_fig3h_figS28.csv` in this repository is a cell-by-cell transcription of those cells (sheet, cell, header, value).
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13507266-10.1038--s41467-026-75926-5-in-situ-ftir-spectra.git
   cd Nature-Communications-2026-PMC13507266-10.1038--s41467-026-75926-5-in-situ-ftir-spectra
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy global generator (`np.random.seed`, the `RandomState` Mersenne Twister), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   NumPy legacy RandomState, np.random.seed(7); 15 spectra x 1000 points; normal draws 0-14999
     Figure 3    absorbance  13140 of  13140 cells equal the generated value as printed
     Figure 3    wavenumber   1000 of   1000 cells equal the generated value as printed
     Figure S28  absorbance  15000 of  15000 cells equal the generated value as printed
     Figure S28  wavenumber   1000 of   1000 cells equal the generated value as printed
     largest |published - generated| (absorbance): 5.00e-06
   30140 of 30140 cells reproduced (28140 of 28140 absorbance values, 2000 of 2000 wavenumbers)
   ```
   Success is the last line `30140 of 30140 cells reproduced` and exit status 0. The script writes `compare.csv`, with the published value, the exact generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into a Python session:
   ```python
   import numpy as np
   x = np.linspace(1150, 1550, 1000)
   np.random.seed(7)
   E = 0.0
   h1 = 0.22 / (1 + np.exp(-14 * (E - 0.16)))
   h2 = 0.48 / (1 + np.exp(-11 * (E - 0.22)))
   h3 = 0.22 / (1 + np.exp(-14 * (E - 0.45)))
   y = (h1 / (1 + ((x - 1238) / 8.5) ** 2) + h2 / (1 + ((x - 1388) / 7) ** 2)
        + h3 / (1 + ((x - 1422) / 7) ** 2) + 0.005 * np.sin((x - 1150) / 100)
        + np.random.normal(0, 0.004, 1000))
   print(np.round(y[:4], 5))
   ```
   It prints `[ 0.00699 -0.00161  0.0004   0.00193]`. These are sheet `Figure S28` cells B4, B5, B6 and B7 (0.00699, −0.00161, 0.0004, 0.00193, column "0 V") and, identically, sheet `Figure 3` cells CQ4:CQ7 (column "0.7").

## Dataset

Fig. 3h is a contour map of absorbance against wavenumber and potential for "the h PSFZ + PSFM physical mixture"; the caption reads: "Presented are the potential-dependent in situ FTIR contour plots of g PSFZM and the h PSFZ + PSFM physical mixture, acquired in an O2-saturated electrolyte." Supplementary Fig. 28 shows the same mixture as stacked spectra: "The ORR electrochemical in-situ FTIR spectra of PSFZ + PSFM physical mixture catalyst collected in an incremental voltage configuration. Source data for Supplementary Fig. 28 are provided as a Source Data file." (Supplementary Information, p. 29).

The Methods ("In-situ FTIR spectrometry") state: "The in-situ FTIR measurements were conducted using a combination of the TENSOR II FTIR spectrophotometer and a CHI 760 electrochemical workstation." The Results draw a mechanistic conclusion from it: "The nearly six-fold enhancement of the peroxide-related signal in the PSFZ + PSFM physical mixture indicates substantial" peroxide accumulation, "consistent with a conventional decoupled" tandem process (citing Fig. 3h and Supplementary Fig. 28). The Data availability statement says: "Source data are provided with this paper."

The words "simulated" and "random" in the article refer to STEM image simulation, DFT solvation, "simulated wastewater" and Zn-site statistics; none refers to the FTIR spectra.

## Finding

The complete program that writes every reproduced cell:

```python
import numpy as np

# wavenumber axis: 1000 points from 1150 to 1550 cm-1 (printed to 2 decimals)
wavenumber = np.linspace(1150, 1550, 1000)

# 15 potentials, 0 to 0.7 V in steps of 0.05 V
potentials = np.arange(0, 0.75, 0.05)

np.random.seed(7)
spectra = []
for E in potentials:
    # band heights: logistic functions of the potential
    h1238 = 0.22 / (1 + np.exp(-14 * (E - 0.16)))
    h1388 = 0.48 / (1 + np.exp(-11 * (E - 0.22)))
    h1422 = 0.22 / (1 + np.exp(-14 * (E - 0.45)))
    # three Lorentzian bands plus a sine baseline
    y = (h1238 / (1 + ((wavenumber - 1238) / 8.5) ** 2)
         + h1388 / (1 + ((wavenumber - 1388) / 7) ** 2)
         + h1422 / (1 + ((wavenumber - 1422) / 7) ** 2)
         + 0.005 * np.sin((wavenumber - 1150) / 100))
    # noise: 1000 normal draws per spectrum
    y = y + np.random.normal(0, 0.004, 1000)
    spectra.append(np.round(y, 5))

# Supplementary Fig. 28, sheet "Figure S28": A4:A1003 wavenumbers, B..P = spectra 0..14
figS28_wavenumber = np.round(wavenumber, 2)
figS28_columns = spectra
# Fig. 3h, sheet "Figure 3": CP4:CP1003 wavenumbers, CQ..DE = spectra 0..14, first 876 rows only
fig3h_columns = [s[:876] for s in spectra]
```

- **Values.** Each band height is a logistic function of the potential that levels off at 0.22, 0.48 and 0.22 (midpoints 0.16, 0.22 and 0.45 V); the band half-widths are 8.5, 7 and 7 cm⁻¹; the noise is normal with SD 0.004; the baseline is a sine of amplitude 0.005 that is 0 at 1150 cm⁻¹.
- **Stream positions.** Spectrum *k* (0–14) uses normal draws 1000*k* to 1000*k* + 999 of the seed-7 stream; draw *i* of a spectrum is row 4 + *i* of the sheet. All 15,000 draws are used, in order, by one loop.
- **Column order.** Spectrum *k* is column *k* of both blocks. Fig. S28 heads it "0.05*k* V" (the potential the program uses); Fig. 3h heads it "0.7 − 0.05*k*".
- **Rows.** Fig. S28 holds all 1,000 rows (1150–1550 cm⁻¹). Fig. 3h's absorbance columns stop at row 879 (1500.35 cm⁻¹); its wavenumber column continues to 1550.
- The paper does not say that these spectra, or any part of them, were simulated.
- The screen fitted a constant offset to 39 short runs of these columns, so its replay kit ("Generator details" below) reproduces only part of each run; with the band curve and the sine baseline in place, every cell reproduces.

See "How to reproduce" for running and checking it.

## Published vs generated values

Generated values are shown rounded to the printed 5 decimals; every cell is in `compare.csv` (built by `readme_tables.py`).

Fig. S28 (sheet `Figure S28`):

<table>
<tr><th rowspan=2>row</th><th rowspan=2>Wavenumber (cm-1)</th><th colspan=2>B: 0 V</th><th colspan=2>H: 0.3 V</th><th colspan=2>L: 0.5 V</th><th colspan=2>P: 0.7 V</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>4</td><td>1150</td><td>0.00699</td><td>0.00699</td><td>-0.00181</td><td>-0.00181</td><td>0.00195</td><td>0.00195</td><td>0.00659</td><td>0.00659</td></tr>
<tr><td>5</td><td>1150.4</td><td>-0.00161</td><td>-0.00161</td><td>-0.00256</td><td>-0.00256</td><td>0.00133</td><td>0.00133</td><td>0.00682</td><td>0.00682</td></tr>
<tr><td>6</td><td>1150.8</td><td>0.0004</td><td>0.00040</td><td>-0.00091</td><td>-0.00091</td><td>0.00552</td><td>0.00552</td><td>-0.0001</td><td>-0.00010</td></tr>
<tr><td>390</td><td>1304.55</td><td>0.00534</td><td>0.00534</td><td>0.00738</td><td>0.00738</td><td>0.00726</td><td>0.00726</td><td>0.00803</td><td>0.00803</td></tr>
<tr><td>391</td><td>1304.95</td><td>0.00491</td><td>0.00491</td><td>0.00383</td><td>0.00383</td><td>0.01709</td><td>0.01709</td><td>0.01156</td><td>0.01156</td></tr>
<tr><td colspan=10>rows in between: see compare.csv</td></tr>
<tr><td>1001</td><td>1549.2</td><td>-0.00562</td><td>-0.00562</td><td>-0.00187</td><td>-0.00187</td><td>-0.01156</td><td>-0.01156</td><td>-0.00154</td><td>-0.00154</td></tr>
<tr><td>1002</td><td>1549.6</td><td>-0.00619</td><td>-0.00619</td><td>-0.00812</td><td>-0.00812</td><td>-6e-05</td><td>-0.00006</td><td>-0.00633</td><td>-0.00633</td></tr>
<tr><td>1003</td><td>1550</td><td>-0.0064</td><td>-0.00640</td><td>-0.00634</td><td>-0.00634</td><td>0.00127</td><td>0.00127</td><td>-0.0039</td><td>-0.00390</td></tr>
</table>

Fig. 3h (sheet `Figure 3`; same numbers, headers reversed):

<table>
<tr><th rowspan=2>row</th><th rowspan=2>Wavenumber (cm-1)</th><th colspan=2>CQ: 0.7</th><th colspan=2>CW: 0.4</th><th colspan=2>DA: 0.2</th><th colspan=2>DE: 0</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>4</td><td>1150</td><td>0.00699</td><td>0.00699</td><td>-0.00181</td><td>-0.00181</td><td>0.00195</td><td>0.00195</td><td>0.00659</td><td>0.00659</td></tr>
<tr><td>5</td><td>1150.4</td><td>-0.00161</td><td>-0.00161</td><td>-0.00256</td><td>-0.00256</td><td>0.00133</td><td>0.00133</td><td>0.00682</td><td>0.00682</td></tr>
<tr><td>390</td><td>1304.55</td><td>0.00534</td><td>0.00534</td><td>0.00738</td><td>0.00738</td><td>0.00726</td><td>0.00726</td><td>0.00803</td><td>0.00803</td></tr>
<tr><td>391</td><td>1304.95</td><td>0.00491</td><td>0.00491</td><td>0.00383</td><td>0.00383</td><td>0.01709</td><td>0.01709</td><td>0.01156</td><td>0.01156</td></tr>
<tr><td colspan=10>rows in between: see compare.csv</td></tr>
<tr><td>878</td><td>1499.95</td><td>-0.00528</td><td>-0.00528</td><td>-0.00103</td><td>-0.00103</td><td>-0.00555</td><td>-0.00555</td><td>0.0042</td><td>0.00420</td></tr>
<tr><td>879</td><td>1500.35</td><td>-0.00288</td><td>-0.00288</td><td>0.0014</td><td>0.00140</td><td>-0.00283</td><td>-0.00283</td><td>0.00284</td><td>0.00284</td></tr>
</table>

## Figure 3h and Supplementary Fig. 28 compared with the source data

Both published panels are raster images: Fig. 3h is a colour map, and Fig. S28 has no y-axis ticks. Neither can take point markers, so `make_overlays.py` replots each panel from the file next to the published one and measures the published image (x calibration from its labelled ticks). Numbers from `figure_comparison.csv`:

| panel | what was compared | result |
|---|---|---|
| Fig. 3h | brightness along the 1238, 1388 and 1422 cm⁻¹ bands at the 13 labelled potentials 0.1–0.7 V vs the file's absorbance | r = 1.00, 0.86 and 0.99 with Fig. 3h's own column labels; r = −0.55, −0.53 and −0.87 with the labels reversed (as in Fig. S28) |
| Fig. 3h | axis ranges | published map 1149–1549 cm⁻¹, 0.1–0.7 V; file block 1150–1500.35 cm⁻¹, 0–0.7 V |
| Fig. 3h | mean colour at 1505–1545 cm⁻¹ (beyond the block's last row) | (23, 118, 184), the blue of the map's background, not blank page |
| Fig. S28 | number of spectra | 15 traces; 15 file columns |
| Fig. S28 | band maxima of the bottom spectrum (±0.9 cm⁻¹, one pixel) | published 1237.0, 1387.0, 1422.3 cm⁻¹; file column "0.7 V" 1238.09, 1388.24, 1421.47 cm⁻¹ |
| Fig. S28 | height of the 1388 cm⁻¹ band of each trace vs the file's band height | 14 of 15 traces measurable; r = 0.999 with the top trace = column B ("0 V"), r = −0.846 in the opposite order |

- **Fig. 3h** plots the file's values: band brightness rises with the file's band heights when the columns carry Fig. 3h's labels (0.7 V for the column with the smallest bands). The published map is coloured out to 1549 cm⁻¹, beyond the block's last row (1500.35 cm⁻¹); the rows from 1500.75 to 1550 cm⁻¹ are in the Fig. S28 sheet only. The plotted potentials stop at 0.1 V, so the columns labelled 0.05 and 0 are not shown.
- **Fig. S28** plots the same 15 spectra, with the smallest bands at the top: the band heights match the file's columns in sheet order, top trace = column B. Band positions agree within about one pixel.

## Figure overlays

Each image shows the published panel on the left and a replot of the Source Data values, with the published axis limits, on the right.

![Fig. 3h: published, and with the Source Data values replotted](overlays/figure_3h_overlay.png)

Fig. 3h of Wang et al. 2026 (CC BY 4.0), next to a replot of the Source Data values.

![Fig. S28: published, and with the Source Data values replotted](overlays/figure_S28_overlay.png)

Supplementary Fig. 28 of Wang et al. 2026 (CC BY 4.0), next to a replot of the Source Data values.

## Supporting observations

From `python checks.py` (observations 1–7; no generator needed except in 5 and 6) and the Peer Review File (8):

1. **Same numbers in two sheets, opposite labels.** All 13,140 absorbance cells of Fig. 3h (CQ4:DE879) equal the cells at the same positions in sheet `Figure S28` (B4:P879). Fig. 3h heads its columns 0.7, 0.65, … 0; Fig. S28 heads the same columns "0 V", "0.05 V", … "0.7 V".
2. **Wavenumber grid.** All 1,000 wavenumbers equal `round(linspace(1150, 1550, 1000), 2)`: steps of 0.40 cm⁻¹ (959) and 0.41 cm⁻¹ (40).
3. **Printed precision.** Every absorbance value is a multiple of 1e−5 (5 decimals), the precision of `np.round(y, 5)`.
4. **Peak ratio.** The legend of Fig. 3h prints "H2O2:O2 Peak ratio = 2.21:1". The ratio of the file's band maxima (1375–1400 vs 1410–1435 cm⁻¹) runs from 2.09 to 8.22 across the 15 columns; no column gives 2.21. The program's asymptotic heights give 0.48/0.22 = 2.18.
5. **The draws.** Subtracting 0.004 × the seed-7 draws leaves a smooth remainder: the mean |second difference| is 8.21e−05 at scale 0.004, 9.2e−05 at 0.00399 or 0.00401, and 1.40e−02 with the draws shifted by one row.
6. **The curve.** Published values minus the smooth curve have SD 0.00395 over 15,000 cells and correlate with the seed-7 draws at r = 1.000000 (r = 0.017 with the draws shifted by one). The largest |published − (curve + 0.004 z)| is 5.00e−06, half the printed step.
7. **Figure comparison.** See the section above.
8. **Peer review.** The Peer Review File (Supplementary file MOESM5, [nature.com article page](https://www.nature.com/articles/s41467-026-75926-5)) shows that the physical-mixture spectra were added in revision. Round 1, Reviewer #3, comment 3: "Moreover, during the in situ reaction, PSFZM and PSFZ exhibit nearly identical adsorption evolution of the intermediates. How, then, can the latter be inferred to continuously accumulate H2O2? As such, the results remain inconclusive." The authors replied: "we have thoroughly revised the manuscript and incorporated new evidence derived from Differential Electrochemical Mass Spectrometry (DEMS) and FTIR analysis of a physical mixture of PSFZ and PSFM." and "Operando FTIR shows that the physical mixture exhibits much stronger *H2O2 accumulation than PSFZM." To Reviewer #1 (round 1, comment 1) they wrote: "we have supplemented our findings with new in situ FTIR and isotope-resolved differential electrochemical mass spectrometry (DEMS) evidence." No reviewer asked for raw data or commented on the values; all three reviewers recommended acceptance in round 2.

## Not explained

- **Fig. 3m–o (DEMS traces).** Sheet `Figure 3`, columns HB–HG (PSFZM), HJ–HO (PSFZ) and HR–HW (PSFM), 1,300 rows each (23,400 cells), are the time-resolved DEMS traces added in the same revision. `dems_stream_check.py` shows that the point-to-point changes of every trace follow those of 1,300 consecutive `np.random.default_rng(seed).standard_normal()` draws: seed 7 for PSFZM, 11 for PSFZ, 23 for PSFM, trace *j* (sheet order m/z = 37, 36, 38, 20, 19, 18) at draws 1301 + 2601*j* onwards. The correlations of first differences are 0.647 to 0.940; the controls (the same block shifted by five draws, or another material's seed) stay within ±0.066. The traces also contain a component built from the 1,300 draws just before each block, a step signal and a slow drift; no recipe found reproduces the printed values, so none of these cells is counted as reproduced. The rngdetect screen did not report these columns.
- **The 2.21:1 peak ratio** printed in Fig. 3h does not equal any column's band-maximum ratio in the file (observation 4); how it was computed is not stated.
- **Opposite labels.** Why the two sheets label the same columns in opposite potential order is not explained; the published Fig. 3h follows its own labels.

## Open checks

- Recover the full recipe of the Fig. 3m–o DEMS traces (step heights and time constants, the drift, and how the preceding 1,300 draws enter).
- `scan_workbook.py` correlated first differences of every numeric run of ≥ 100 cells in the workbook (all sheets) against four NumPy streams over 126 seeds (`screen/workbook_diff_scan.txt`). It found only the Fig. 3h/S28 and Fig. 3m–o columns. Other generators, seeds and structures were not searched.
- The other in situ FTIR panels (Fig. 3g, 3i–k) were not reported by the rngdetect screen or by `scan_workbook.py`; they were not examined further.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.0056414834230459655, 0.004002132705561656, 474)` | — | 346–473 | 18 of 128 |
| F1B2 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.0060868405039725395, 0.0040001862687962025, 1454)` | — | 1369–1453 | 18 of 84 |
| F1B3 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.006747742086214659, 0.004008248911282082, 2441)` | — | 2383–2440 | 10 of 58 |
| F1B4 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.007647878534997623, 0.003999895601011606, 3431)` | — | 3389–3430 | 9 of 40 |
| F1B5 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.008672272327303054, 0.003998153053863512, 4425)` | — | 4391–4424 | 4 of 33 |
| F1B6 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.009654853548063612, 0.003995079305815148, 5418)` | — | 5391–5417 | 4 of 26 |
| F1B7 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.0104747621439312, 0.003989161195765543, 6414)` | — | 6390–6413 | 4 of 23 |
| F1B8 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.011109339775566078, 0.003994974807785054, 7410)` | — | 7386–7409 | 3 of 24 |
| F1B9 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.012649689605449327, 0.004003257580747907, 14402)` | — | 14378–14401 | 5 of 24 |
| F1B10 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.011597481489920175, 0.004000779274693386, 8408)` | — | 8385–8407 | 6 of 23 |
| F1B11 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.011962596487739363, 0.004000771745590425, 9406)` | — | 9383–9405 | 5 of 23 |
| F1B12 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.01223576646787047, 0.004004447067373375, 10404)` | — | 10381–10403 | 6 of 23 |
| F1B13 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.012425925853902287, 0.0039963155599676455, 11403)` | — | 11380–11402 | 3 of 23 |
| F1B14 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.012535672430420702, 0.003996143171938573, 12403)` | — | 12380–12402 | 5 of 22 |
| F1B15 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.012609524127388888, 0.003998882618333823, 13402)` | — | 13379–13401 | 6 of 22 |
| F1B16 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.0068295669951233, 0.003984689751903075, 2388)` | — | 2370–2387 | 3 of 18 |
| F1B17 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.005810712739653296, 0.004002033764594644, 336)` | — | 319–335 | 2 of 16 |
| F1B18 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.006247959800512489, 0.0040192981606036295, 1361)` | — | 1344–1360 | 3 of 16 |
| F1B19 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.005763036451779249, 0.0039861441689120055, 491)` | — | 475–490 | 4 of 15 |
| F1B20 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.00770274045290274, 0.003993045203227892, 3394)` | — | 3381–3393 | 2 of 13 |
| F2B1 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.00559881690869795, 0.004000888057993139, 441)` | — | 403–440 | 31 of 38 |
| F2B2 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.006718765494781251, 0.0040011392138018225, 2424)` | — | 2397–2423 | 19 of 27 |
| F2B3 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.011109339775566078, 0.003994974807785054, 7410)` | — | 7386–7409 | 3 of 24 |
| F2B4 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.012649689605449327, 0.004003257580747907, 14402)` | — | 14378–14401 | 5 of 24 |
| F2B5 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.007622613717494082, 0.0040004396360488505, 3421)` | — | 3398–3420 | 11 of 23 |
| F2B6 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.009647417006814747, 0.003995642105379861, 5416)` | — | 5393–5415 | 1 of 22 |
| F2B7 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.010472648750326724, 0.003997869529413814, 6413)` | — | 6390–6412 | 5 of 22 |
| F2B8 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.011597481489920175, 0.004000779274693386, 8408)` | — | 8385–8407 | 6 of 23 |
| F2B9 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.011962596487739363, 0.004000771745590425, 9406)` | — | 9383–9405 | 5 of 23 |
| F2B10 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.01223576646787047, 0.004004447067373375, 10404)` | — | 10381–10403 | 6 of 23 |
| F2B11 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.012425925853902287, 0.0039963155599676455, 11403)` | — | 11380–11402 | 3 of 23 |
| F2B12 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.012535672430420702, 0.003996143171938573, 12403)` | — | 12380–12402 | 5 of 22 |
| F2B13 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.012609524127388888, 0.003998882618333823, 13402)` | — | 13379–13401 | 6 of 22 |
| F2B14 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.008652756271679711, 0.004001939299676433, 4418)` | — | 4396–4417 | 7 of 21 |
| F2B15 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.0056047, 0.0039992, 407)` | — | 391–406 | 16 of 16 |
| F2B16 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.00604163560462296, 0.004000819963689849, 1427)` | — | 1411–1426 | 13 of 16 |
| F2B17 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.005616, 0.0040003, 389)` | — | 377–388 | 12 of 12 |
| F2B18 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.00604775972790222, 0.004002664506847201, 1405)` | — | 1393–1404 | 8 of 12 |
| F2B19 | 41467_2026_75926_MOESM6_ESM.xlsx | `np.random.seed(7)`, then `np.random.normal(0.005631129500168941, 0.004000779288460713, 377)` | — | 367–376 | 6 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `source_data_fig3h_figS28.csv` | transcription of the Fig. 3h and Fig. S28 blocks (30,140 cells) |
| `source_data_fig3m_o_dems.csv` | transcription of the Fig. 3m–o DEMS traces (not reproduced) |
| `transcribe.py` | writes the two transcriptions from the Source Data workbook |
| `replay.py` | regenerates the spectra, compares every cell, writes `compare.csv` |
| `compare.csv` | published, generated and diff for every cell |
| `checks.py` | supporting observations 1–7 |
| `make_overlays.py`, `overlays/` | figure comparison images and `figure_comparison.csv` |
| `figure_comparison.csv` | numbers measured on the published panels |
| `readme_tables.py` | prints the README tables from `compare.csv` |
| `dems_stream_check.py`, `dems_stream_check.csv` | correlation evidence for Fig. 3m–o |
| `scan_workbook.py`, `screen/workbook_diff_scan.txt` | workbook-wide first-difference scan and its output |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding; Acknowledgements). "The authors would like to acknowledge the National Natural Science Foundation of China (Nos. 22176125, 22178220, 22376222, 22403108), the Deutsche Forschungsgemeinschaft (DFG) under Germany´s Excellence Strategy-EXC 2089/2-390776260, Shanghai Natural Science Foundation (25ZR1401168), the Key Program for International S&T Cooperation Projects (2024YFC3712104) the China Postdoctoral Science Foundation (2022M722081), Science and Technology Innovation Program of Hunan Province (2023RC1012), and Central South University Research Program of Advanced Interdisciplinary Studies (2023QYJC012)." "We acknowledge funding and support from the Deutsche Forschungsgemeinschaft (DFG) under Germany´s Excellence Strategy e-conversion 2.0, the Bavarian Program Solar Technologies Go Hybrid (SolTech) and the Center for NanoScience (CeNS). H.Z. acknowledges the Alexander von Humboldt Foundation for a postdoctoral fellowship at LMU Munich. We thank the Young Elite Scientists Sponsorship Program by CAST and the Center for Advanced Electronic Materials and Devices (AEMD) for their support."
