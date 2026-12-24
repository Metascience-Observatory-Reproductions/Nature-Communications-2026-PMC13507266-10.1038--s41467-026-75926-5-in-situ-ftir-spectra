"""Regenerate the in situ FTIR spectra of Fig. 3h and Supplementary Fig. 28 (Source Data file
41467_2026_75926_MOESM6_ESM.xlsx) with NumPy, and compare every cell with the transcription.

Recipe (one program, seed set once, draws in order):
    wavenumber = np.linspace(1150, 1550, 1000)
    np.random.seed(7)
    for E in np.arange(0, 0.75, 0.05):          # 15 spectra
        three Lorentzian bands (1238, 1388, 1422 cm-1) whose heights are logistic in E
        + 0.005 * sin((wavenumber - 1150) / 100)
        + np.random.normal(0, 0.004, 1000)
Spectrum k (k = 0..14) is column k of each block: Fig. S28 columns B..P (headed "0 V" .. "0.7 V"),
Fig. 3h columns CQ..DE (headed 0.7 .. 0). Values are printed rounded to 5 decimals,
wavenumbers to 2 decimals. Fig. 3h holds the first 876 wavenumbers only.

Writes compare.csv (published, generated = exact float before rounding, diff = published -
generated) and exits 1 unless every cell equals the generated value at its printed precision.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# ---- the generating program -------------------------------------------------------------
wavenumber = np.linspace(1150, 1550, 1000)
potentials = np.arange(0, 0.75, 0.05)
np.random.seed(7)
spectra = []
for E in potentials:
    h1238 = 0.22 / (1 + np.exp(-14 * (E - 0.16)))
    h1388 = 0.48 / (1 + np.exp(-11 * (E - 0.22)))
    h1422 = 0.22 / (1 + np.exp(-14 * (E - 0.45)))
    y = (h1238 / (1 + ((wavenumber - 1238) / 8.5) ** 2)
         + h1388 / (1 + ((wavenumber - 1388) / 7) ** 2)
         + h1422 / (1 + ((wavenumber - 1422) / 7) ** 2)
         + 0.005 * np.sin((wavenumber - 1150) / 100))
    y = y + np.random.normal(0, 0.004, 1000)
    spectra.append(y)
spectra = np.array(spectra).T          # 1000 wavenumbers x 15 spectra

# ---- compare with the transcription --------------------------------------------------------
FIRST_COL = {"Figure 3": "CP", "Figure S28": "A"}
FIRST_ROW = 4


def col_index(letters):
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n


rows = list(csv.DictReader(open(HERE / "source_data_fig3h_figS28.csv")))
out = []
n_ok = {"wavenumber": 0, "absorbance": 0}
n_all = {"wavenumber": 0, "absorbance": 0}
per_sheet = {}
for r in rows:
    i = int(r["row"]) - FIRST_ROW                       # wavenumber index 0..999
    k = col_index(r["column"]) - col_index(FIRST_COL[r["sheet"]])   # 0 = wavenumber column
    pub = float(r["value"])
    if r["quantity"] == "wavenumber":
        gen, dec, draw = float(wavenumber[i]), 2, ""
    else:
        gen, dec, draw = float(spectra[i, k - 1]), 5, (k - 1) * 1000 + i
    ok = round(gen, dec) == pub
    q = r["quantity"]
    n_all[q] += 1
    n_ok[q] += ok
    s = per_sheet.setdefault((r["sheet"], q), [0, 0])
    s[0] += ok
    s[1] += 1
    d = pub - gen
    out.append({
        "sheet": r["sheet"], "cell": r["cell"], "quantity": q, "header": r["header"],
        "spectrum": "" if q == "wavenumber" else k - 1, "normal_draw": draw,
        "published": r["cell_text"], "generated": repr(gen),
        "diff": "0" if d == 0 else f"{d:.2e}",
    })

with open(HERE / "compare.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)

print("NumPy legacy RandomState, np.random.seed(7); 15 spectra x 1000 points; normal draws 0-14999")
for (sheet, q), (a, b) in sorted(per_sheet.items()):
    print(f"  {sheet:<11} {q:<10} {a:>6} of {b:>6} cells equal the generated value as printed")
print(f"  largest |published - generated| (absorbance): "
      f"{max(abs(float(o['published']) - float(o['generated'])) for o in out if o['quantity'] == 'absorbance'):.2e}")
total_ok = n_ok["wavenumber"] + n_ok["absorbance"]
total = n_all["wavenumber"] + n_all["absorbance"]
print(f"{total_ok} of {total} cells reproduced "
      f"({n_ok['absorbance']} of {n_all['absorbance']} absorbance values, "
      f"{n_ok['wavenumber']} of {n_all['wavenumber']} wavenumbers)")
sys.exit(0 if total_ok == total else 1)
