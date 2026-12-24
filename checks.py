"""Consistency checks on the Fig. 3h and Supplementary Fig. 28 source data that need no
generator (observations 1-6), and the comparison with the published Fig. 3h panel (7).

Reads source_data_fig3h_figS28.csv (the transcription) and figure_comparison.csv (written by
make_overlays.py). Observation 5 uses the seeded draws only to show what is left after they
are subtracted.
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "source_data_fig3h_figS28.csv")))


def block(sheet):
    """Return (wavenumbers, headers, matrix rows x 15) for one sheet, NaN where empty."""
    wn = {}
    cols = []
    cells = {}
    heads = {}
    for r in rows:
        if r["sheet"] != sheet:
            continue
        i = int(r["row"])
        if r["quantity"] == "wavenumber":
            wn[i] = float(r["value"])
        else:
            if r["column"] not in heads:
                heads[r["column"]] = r["header"]
                cols.append(r["column"])
            cells[(i, r["column"])] = float(r["value"])
    idx = sorted(wn)
    M = np.full((len(idx), len(cols)), np.nan)
    for a, i in enumerate(idx):
        for b, c in enumerate(cols):
            M[a, b] = cells.get((i, c), np.nan)
    return np.array([wn[i] for i in idx]), [heads[c] for c in cols], M, idx


wn3, head3, M3, rows3 = block("Figure 3")
wnS, headS, MS, rowsS = block("Figure S28")

print("1. Fig. 3h and Supplementary Fig. 28 hold the same numbers, with opposite potential labels.")
n3 = int(np.sum(~np.isnan(M3)))
filled = ~np.isnan(M3)
same = int(np.sum(M3[filled] == MS[filled]))
last = max(r for r, ok in zip(rows3, filled.any(1)) if ok)
print(f"   Fig. 3h (sheet 'Figure 3', CQ4:DE{last}) has {n3} absorbance cells; {same} of them equal the "
      f"cell at the same row and column position of sheet 'Figure S28' (B4:P{last}).")
print(f"   Fig. 3h headers, columns CQ..DE: {', '.join(head3)}")
print(f"   Fig. S28 headers, columns B..P:  {', '.join(headS)}")
print(f"   Fig. 3h stops at row {last} (wavenumber {wn3[last - 4]:.2f} cm-1); its wavenumber column and "
      f"Fig. S28 continue to row {rowsS[-1]} ({wnS[-1]:.0f} cm-1), so Fig. S28 has "
      f"{int(np.sum(~np.isnan(MS))) - n3} more absorbance cells.")

print("2. Wavenumber grid.")
lin = np.linspace(1150, 1550, 1000)
steps, counts = np.unique(np.round(np.diff(wnS), 2), return_counts=True)
print(f"   Fig. S28 wavenumbers equal round(linspace(1150, 1550, 1000), 2) in "
      f"{int(np.sum(np.round(lin, 2) == wnS))} of {len(wnS)} rows; steps "
      + ", ".join(f"{s:.2f} cm-1 x {c}" for s, c in zip(steps, counts)) + ".")
print(f"   Fig. 3h wavenumbers equal Fig. S28's in {int(np.sum(wn3 == wnS))} of {len(wn3)} rows.")
print("3. Printed precision.")
dec = [len(r["cell_text"].split(".")[1]) if "." in r["cell_text"] and "e" not in r["cell_text"].lower()
       else None for r in rows if r["quantity"] == "absorbance"]
sci = sum(1 for r in rows if r["quantity"] == "absorbance" and "e" in r["cell_text"].lower())
print(f"   {len(dec)} absorbance cells; at most {max(d for d in dec if d is not None)} decimals; "
      f"{sci} printed in exponent form (e.g. -3e-05). Every value is a multiple of 1e-5: "
      f"{all(abs(v * 1e5 - round(v * 1e5)) < 1e-6 for v in MS[~np.isnan(MS)])}.")

print("4. Peak heights and the printed 'H2O2:O2 Peak ratio = 2.21:1' (Fig. 3h).")
m_h = (wnS >= 1375) & (wnS <= 1400)
m_o = (wnS >= 1410) & (wnS <= 1435)
print("   Fig. 3h label | max 1375-1400 cm-1 | max 1410-1435 cm-1 | ratio")
ratios = []
for k in range(15):
    h = np.nanmax(M3[m_h[: len(M3)], k])
    o = np.nanmax(M3[m_o[: len(M3)], k])
    ratios.append(h / o)
    print(f"   {head3[k]:>13} | {h:18.5f} | {o:18.5f} | {h / o:.2f}")
print(f"   The ratio of the two band maxima runs from {min(ratios):.2f} to {max(ratios):.2f}; "
      f"no column gives 2.21 exactly at two decimals: {not any(round(x, 2) == 2.21 for x in ratios)}.")

print("5. What is left after subtracting 0.004 x the seed-7 normal draws (column k uses draws "
      "1000k to 1000k+999).")
np.random.seed(7)
Z = np.random.normal(0, 1, (15, 1000)).T
for s in (0.0039, 0.00399, 0.004, 0.00401, 0.0041):
    rough = np.mean(np.abs(np.diff(MS - s * Z, 2, axis=0)))
    print(f"   scale {s:.5f}: mean |second difference| of the remainder = {rough:.2e}")
Zs = np.roll(Z, 1, axis=0)
print(f"   same, with the draws shifted by one row: "
      f"{np.mean(np.abs(np.diff(MS - 0.004 * Zs, 2, axis=0))):.2e}")
print("6. Noise level.")
np.random.seed(7)
x = np.linspace(1150, 1550, 1000)
curve = np.zeros((1000, 15))
for k, E in enumerate(np.arange(0, 0.75, 0.05)):
    curve[:, k] = (0.22 / (1 + np.exp(-14 * (E - 0.16))) / (1 + ((x - 1238) / 8.5) ** 2)
                   + 0.48 / (1 + np.exp(-11 * (E - 0.22))) / (1 + ((x - 1388) / 7) ** 2)
                   + 0.22 / (1 + np.exp(-14 * (E - 0.45))) / (1 + ((x - 1422) / 7) ** 2)
                   + 0.005 * np.sin((x - 1150) / 100))
noise = MS - curve
print(f"   published minus the smooth curve: SD {noise.std():.5f} (all 15,000 cells), "
      f"correlation with the seed-7 draws r = {np.corrcoef(noise.ravel(), Z.ravel())[0, 1]:.6f}, "
      f"with the draws shifted by one r = {np.corrcoef(noise.ravel(), Zs.ravel())[0, 1]:.3f}.")
print(f"   largest |published - (curve + 0.004 z)| = {np.max(np.abs(MS - curve - 0.004 * Z)):.2e} "
      "(half the printed step is 5e-06).")

print("7. Comparison with the published panels (figure_comparison.csv, from make_overlays.py).")
fc = HERE / "figure_comparison.csv"
if fc.exists():
    for r in csv.DictReader(open(fc)):
        print(f"   {r['panel']}: {r['what']}: {r['result']}")
else:
    print("   figure_comparison.csv not found: run make_overlays.py first.")
