"""Search the whole Source Data workbook for other columns that contain seeded NumPy draws.

The rngdetect screen fits value = a + b * draw on runs of a column, so it misses draws added to a
curve (a spectrum, a step signal). This scan compares point-to-point changes instead: for every
numeric run of >= 100 cells in every sheet (monotonic runs, i.e. axes, skipped), windows of 512
first differences (one window every 4,096 rows) are correlated with the first differences of
32,768 draws of four NumPy streams at every offset:
    np.random.RandomState(seed).standard_normal / .random_sample
    np.random.default_rng(seed).standard_normal / .random
for seeds 0-100 and 1024, 1234, 12345, 1314, 2020-2026, 2333, 256, 314, 3407, 4096, 512, 520,
666, 888, 999, 1000, 8888, 9999. A window is reported when |r| > 0.5 (chance maximum over all
offsets is about 0.2 for 512 differences).

Reads sources/41467_2026_75926_MOESM6_ESM.xlsx; writes screen/workbook_diff_scan.txt.
Takes about 6 minutes on one core.
"""

import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import openpyxl
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
XLSX = HERE / "sources" / "41467_2026_75926_MOESM6_ESM.xlsx"
OUT = HERE / "screen" / "workbook_diff_scan.txt"
W, N, STRIDE = 512, 32768, 4096
SEEDS = sorted(set(list(range(0, 101)) + [42, 123, 1234, 12345, 2020, 2021, 2022, 2023, 2024, 2025, 2026,
                                          666, 888, 999, 1000, 314, 520, 1314, 2333, 3407, 8888, 9999,
                                          100, 256, 512, 1024, 4096]))


def numeric_runs():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        ncol = max(len(r) for r in rows)
        for j in range(ncol):
            col = [(r[j] if j < len(r) else None) for r in rows]
            run, start = [], None
            for i, v in enumerate(col + [None]):
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    if start is None:
                        start = i
                    run.append(float(v))
                else:
                    if start is not None and len(run) >= 100:
                        a = np.array(run)
                        d = np.diff(a)
                        if not (np.all(d >= 0) or np.all(d <= 0)) and np.std(d) > 0:
                            yield ws.title, get_column_letter(j + 1), start + 1, a
                    run, start = [], None


def main():
    wins, meta = [], []
    n_cols = n_cells = 0
    for sheet, col, row0, a in numeric_runs():
        n_cols += 1
        n_cells += len(a)
        d = np.diff(a)
        for s in range(0, max(1, len(d) - W + 1), STRIDE):
            w = d[s:s + W]
            if len(w) < W:
                w = np.r_[w, np.zeros(W - len(w))]
            w = w - w.mean()
            nrm = np.linalg.norm(w)
            if nrm == 0:
                continue
            wins.append(w / nrm)
            meta.append((sheet, col, row0 + s))
    wins = np.array(wins)
    WF = np.conj(np.fft.rfft(wins, N, axis=1)).astype(np.complex64)
    hits = []
    t0 = time.time()
    for sd in SEEDS:
        streams = [
            ("RandomState.standard_normal", np.random.RandomState(sd).standard_normal(N + 1), 2.0),
            ("RandomState.random_sample", np.random.RandomState(sd).random_sample(N + 1), 1 / 6),
            ("default_rng.standard_normal", np.random.default_rng(sd).standard_normal(N + 1), 2.0),
            ("default_rng.random", np.random.default_rng(sd).random(N + 1), 1 / 6),
        ]
        for name, x, var in streams:
            F = np.fft.rfft(np.diff(x), N).astype(np.complex64)
            C = np.fft.irfft(WF * F[None, :], N, axis=1)[:, :N - W] / np.sqrt(W * var)
            m = np.abs(C).max(1)
            k = np.abs(C).argmax(1)
            for i in np.where(m > 0.5)[0]:
                hits.append((meta[i], sd, name, int(k[i]), float(C[i, k[i]])))
        if sd % 10 == 0:
            print(f"seed {sd} done ({time.time() - t0:.0f} s)", file=sys.stderr, flush=True)
    by = defaultdict(list)
    for (sheet, col, row), sd, name, k, r in hits:
        by[(sheet, sd, name)].append((col, row, k, r))
    OUT.parent.mkdir(exist_ok=True)
    lines = [f"numeric runs scanned: {n_cols} ({n_cells} cells), windows: {len(wins)}, "
             f"seeds: {len(SEEDS)}, streams: 4, offsets per stream: {N - W}",
             f"windows with |r| > 0.5: {len(hits)}"]
    for (sheet, sd, name), lst in sorted(by.items()):
        lines.append(f"{sheet} | seed {sd} | {name} | {len(lst)} windows: "
                     + "; ".join(f"{c}{r} at draw {k} (r = {x:.2f})" for c, r, k, x in sorted(lst)))
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
