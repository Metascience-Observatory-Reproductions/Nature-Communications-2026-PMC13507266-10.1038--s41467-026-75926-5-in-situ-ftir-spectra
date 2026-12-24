"""Fig. 3m-o (DEMS traces): evidence that the 18 traces contain NumPy default_rng normal draws.

This is NOT a reproduction: no recipe found so far reproduces these cells at their printed
precision (see the README, "Not explained"). It measures, for each trace, how closely its
point-to-point changes follow the changes of a block of 1,300 consecutive draws of
np.random.default_rng(seed).standard_normal():

    seed 7  -> PSFZM (Fig. 3m), seed 11 -> PSFZ (Fig. 3n), seed 23 -> PSFM (Fig. 3o)
    trace j = 0..5 in sheet order (m/z = 37, 36, 38, 20, 19, 18) -> draws 1301 + 2601 j onwards

Controls: the same block shifted by five draws (a shift of one is not a control: changes of
white noise are correlated -0.5 with their neighbours), and the same positions in another material's
seed. Writes dems_stream_check.csv.
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEEDS = {"PSFZM": 7, "PSFZ": 11, "PSFM": 23}
N = 1300

with open(HERE / "source_data_fig3m_o_dems.csv") as f:
    rd = csv.reader(f)
    names = next(rd)
    data = np.array([[float(x) for x in row] for row in rd])

streams = {s: np.random.default_rng(s).standard_normal(20000) for s in SEEDS.values()}


def r_diff(v, z):
    return float(np.corrcoef(np.diff(v), np.diff(z))[0, 1])


out = []
for c in range(1, len(names)):
    material = names[c].split()[0]
    j = (c - 1) % 6
    seed = SEEDS[material]
    o = 1301 + 2601 * j
    v = data[:N, c]
    z = streams[seed]
    B = z[o:o + N]
    A1 = z[o - 1300:o]            # the 1,300 draws just before the block, aligned one draw on
    X = np.column_stack([B, A1, np.ones(N)])
    coef, *_ = np.linalg.lstsq(X, v, rcond=None)
    other = [s for s in SEEDS.values() if s != seed][0]
    out.append({
        "column": names[c], "seed": seed, "draws": f"{o}-{o + N - 1}",
        "r_diff": f"{r_diff(v, B):.3f}",
        "r_diff_shifted_by_five": f"{r_diff(v, z[o + 5:o + 5 + N]):.3f}",
        "r_diff_other_seed": f"{r_diff(v, streams[other][o:o + N]):.3f}",
        "scale_of_block": f"{coef[0]:.5f}",
        "scale_of_preceding_block": f"{coef[1]:.5f}",
        "residual_sd_step_signal_not_modelled": f"{np.std(v - X @ coef):.5f}",
    })

with open(HERE / "dems_stream_check.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f"{'column':<16} seed draws        r(diff)  shift 5  other-seed  scale")
for o in out:
    print(f"{o['column']:<16} {o['seed']:>4} {o['draws']:<12} {o['r_diff']:>7}  {o['r_diff_shifted_by_five']:>7}"
          f"  {o['r_diff_other_seed']:>10}  {o['scale_of_block']:>7}")
rs = [float(o["r_diff"]) for o in out]
ctl = [abs(float(o["r_diff_shifted_by_five"])) for o in out] + [abs(float(o["r_diff_other_seed"])) for o in out]
print(f"{len(out)} traces: r(diff) {min(rs):.3f} to {max(rs):.3f}; controls at most {max(ctl):.3f} in absolute value. "
      f"The printed values are not reproduced.")
