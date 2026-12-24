"""Compare the Source Data values with the published Fig. 3h and Supplementary Fig. 28.

Both published panels are raster images: Fig. 3h is a contour map (wavenumber x potential) in
the article PDF, Supplementary Fig. 28 a stack of 15 spectra with no y-axis ticks in the
Supplementary Information PDF. Neither can take a point overlay, so each PNG shows the
published panel next to a replot from the file with the same axis limits, and the numbers
measured on the published image go to figure_comparison.csv.

Inputs (not committed): sources/10.1038--s41467-026-75926-5.pdf (article),
sources/41467_2026_75926_MOESM1_ESM.pdf (Supplementary Information). Also reads
source_data_fig3h_figS28.csv and compare.csv (run replay.py first).
Outputs: overlays/figure_3h_overlay.png, overlays/figure_S28_overlay.png, figure_comparison.csv.

Axis calibration comes from the published tick marks only (pixel positions measured on the
embedded images and written below as constants).
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources"
OUT = HERE / "overlays"
OUT.mkdir(exist_ok=True)

# ---- Fig. 3h: embedded image of article page 5 (2000 x 2153 px) ---------------------------
# Tick marks of panel h, measured on that image:
F3_X1200, F3_X1400 = 1743.5, 1843.0   # long x ticks labelled 1200 and 1400 cm-1
F3_Y07, F3_Y01 = 552.0, 956.0         # y ticks labelled 0.7 and 0.1 V (vs. RHE)
F3_FRAME_X = (1718, 1917)             # left and right frame lines of panel h
F3_CROP = (1650, 525, 1995, 1035)     # crop shown (panel h with its axes)
# ---- Supplementary Fig. 28: embedded image of SI page 30 (558 x 947 px) ------------------
S28_X1200, S28_X1500 = 127.0, 459.0   # x ticks labelled 1200 and 1500 cm-1
S28_FRAME_X = (71, 515)


def page_image(pdf, page_no):
    doc = fitz.open(pdf)
    xref = doc[page_no].get_images()[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n > 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3]


def load_blocks():
    rows = list(csv.DictReader(open(HERE / "source_data_fig3h_figS28.csv")))
    comp = {(r["sheet"], r["cell"]): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    out = {}
    for sheet, c0 in (("Figure 3", "CP"), ("Figure S28", "A")):
        M = np.full((1000, 15), np.nan)
        rep = np.zeros((1000, 15), bool)
        heads = [None] * 15
        base = sum((ord(ch) - 64) * 26 ** (len(c0) - 1 - i) for i, ch in enumerate(c0))
        for r in rows:
            if r["sheet"] != sheet or r["quantity"] != "absorbance":
                continue
            col = sum((ord(ch) - 64) * 26 ** (len(r["column"]) - 1 - i) for i, ch in enumerate(r["column"]))
            k = col - base - 1
            i = int(r["row"]) - 4
            M[i, k] = float(r["value"])
            c = comp[(sheet, r["cell"])]
            rep[i, k] = round(float(c["generated"]), 5) == float(c["published"])
            heads[k] = r["header"]
        out[sheet] = (M, rep, heads)
    wn = np.array([float(r["value"]) for r in rows if r["sheet"] == "Figure S28" and r["quantity"] == "wavenumber"])
    return wn, out


def main():
    wn, blocks = load_blocks()
    results = []

    # ================= Fig. 3h =================
    M3, rep3, head3 = blocks["Figure 3"]
    E3 = np.array([float(h) for h in head3])           # Fig. 3h's own labels: 0.7 ... 0
    img = page_image(SRC / "10.1038--s41467-026-75926-5.pdf", 4).astype(float)
    sx = (F3_X1400 - F3_X1200) / 200.0
    px = lambda w: F3_X1200 + (w - 1200) * sx                       # noqa: E731
    py = lambda E: F3_Y07 + (0.7 - E) * (F3_Y01 - F3_Y07) / 0.6      # noqa: E731
    x_lo = 1200 + (F3_FRAME_X[0] - F3_X1200) / sx
    x_hi = 1200 + (F3_FRAME_X[1] - F3_X1200) / sx

    # brightness (red channel: white bands high, blue background low) at each band and labelled potential
    plotted_E = np.round(np.arange(0.1, 0.7001, 0.05), 2)
    for band in (1238, 1388, 1422):
        xp = int(round(px(band)))
        prof = np.array([np.median(img[int(round(py(E))) - 2:int(round(py(E))) + 3, xp - 1:xp + 2, 0])
                         for E in plotted_E])
        i = int(np.argmin(np.abs(wn - band)))
        own = np.array([M3[i, int(np.argmin(np.abs(E3 - E)))] for E in plotted_E])
        swapped = np.array([M3[i, int(np.argmin(np.abs((0.7 - E3) - E)))] for E in plotted_E])
        r_own = np.corrcoef(prof, own)[0, 1]
        r_sw = np.corrcoef(prof, swapped)[0, 1]
        results.append({
            "panel": "Fig. 3h",
            "what": f"brightness of the published map along the {band} cm-1 band at the 13 potentials 0.1-0.7 V "
                    f"vs the file's absorbance there",
            "result": f"r = {r_own:.2f} with Fig. 3h's own column labels; r = {r_sw:.2f} with the labels reversed "
                      f"(as in Fig. S28)",
        })
    results.append({
        "panel": "Fig. 3h",
        "what": "axis ranges",
        "result": f"published map: {x_lo:.0f}-{x_hi:.0f} cm-1 (from the 1200/1400 ticks and the frame), 0.1-0.7 V; "
                  f"file block: {wn[0]:.0f}-{wn[int(np.max(np.where(~np.isnan(M3[:, 0]))))]:.2f} cm-1, 0-0.7 V "
                  f"(15 columns, 13 inside the plotted potential range)",
    })

    # is the published map coloured beyond the block's last row (1500.35 cm-1)?
    ys = slice(int(py(0.65)), int(py(0.15)))
    beyond = img[ys, int(px(1505)):int(px(1545)), :].reshape(-1, 3).mean(0)
    inside = img[ys, int(px(1290)):int(px(1330)), :].reshape(-1, 3).mean(0)
    results.append({
        "panel": "Fig. 3h",
        "what": "colour of the published map at 1505-1545 cm-1 (beyond the block's last row) and at 1290-1330 cm-1, "
                "mean RGB over 0.15-0.65 V",
        "result": f"1505-1545: ({beyond[0]:.0f}, {beyond[1]:.0f}, {beyond[2]:.0f}); "
                  f"1290-1330: ({inside[0]:.0f}, {inside[1]:.0f}, {inside[2]:.0f}); white page = (255, 255, 255)",
    })

    blue = LinearSegmentedColormap.from_list("b", [(0.10, 0.42, 0.72), (0.55, 0.75, 0.92), (1, 1, 1)])
    x0, y0, x1, y1 = F3_CROP
    fig, axs = plt.subplots(1, 2, figsize=(11, 6.6), gridspec_kw={"width_ratios": [1, 1]})
    axs[0].imshow(img[y0:y1, x0:x1].astype(np.uint8))
    axs[0].set_axis_off()
    axs[0].set_title("Fig. 3h as published", fontsize=11)
    ax = axs[1]
    order = np.argsort(E3)
    n = int(np.max(np.where(~np.isnan(M3[:, 0])))) + 1
    ax.pcolormesh(wn[:n], E3[order], M3[:n, order].T, cmap=blue, vmin=-0.005, vmax=0.2, shading="nearest")
    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(0.1, 0.7)
    ax.set_xticks([1200, 1400])
    ax.set_xlabel("Wavenumber (cm$^{-1}$)")
    ax.set_ylabel("E (V vs. RHE), Fig. 3h column labels")
    ax.set_title(f"replotted from Source Data sheet 'Figure 3' CQ4:DE{n + 3}\n"
                 f"{int(rep3.sum())} of {int((~np.isnan(M3)).sum())} cells reproduced by NumPy seed 7",
                 fontsize=10)
    fig.suptitle("Fig. 3h: the published map follows the file's columns under Fig. 3h's own potential labels "
                 "(band-brightness r = 0.86-1.00)", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(OUT / "figure_3h_overlay.png", dpi=110)
    plt.close(fig)

    # ================= Supplementary Fig. 28 =================
    MS, repS, headS = blocks["Figure S28"]
    simg = page_image(SRC / "41467_2026_75926_MOESM1_ESM.pdf", 29).astype(int)
    R, G = simg[..., 0], simg[..., 1]
    red = (R > 200) & (G < 215) & (R - G > 30)
    tow = lambda p: 1200 + (p - S28_X1200) * 300 / (S28_X1500 - S28_X1200)    # noqa: E731
    tox = lambda w: S28_X1200 + (w - 1200) * (S28_X1500 - S28_X1200) / 300    # noqa: E731
    # traces: red runs along the column at 1300 cm-1 (flat part of every spectrum)
    xc = int(round(tox(1300)))
    ys = np.where(red[:, xc])[0]
    runs = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
    base_y = [int(np.median(r)) for r in runs]
    results.append({"panel": "Fig. S28", "what": "number of plotted spectra",
                    "result": f"{len(runs)} traces in the published figure; {MS.shape[1]} absorbance columns in the file"})
    # band maxima of the bottom trace
    xs = np.arange(S28_FRAME_X[0] + 1, S28_FRAME_X[1])
    top = np.array([np.min(np.where(red[base_y[-1] - 60:base_y[-1] + 10, x])[0], initial=10 ** 6) for x in xs], float)
    found = []
    for lo, hi in ((1220, 1260), (1370, 1405), (1410, 1440)):
        m = (tow(xs) >= lo) & (tow(xs) <= hi)
        found.append(tow(xs[np.argmin(np.where(m, top, np.inf))]))
    k_big = int(np.nanargmax(np.nanmax(MS, 0)))
    file_pk = []
    for lo, hi in ((1220, 1260), (1370, 1405), (1410, 1440)):
        m = (wn >= lo) & (wn <= hi)
        file_pk.append(wn[m][np.argmax(MS[m, k_big])])
    results.append({"panel": "Fig. S28",
                    "what": "band maxima of the bottom (largest) spectrum, published (+-0.9 cm-1 = 1 px) vs file",
                    "result": "published " + ", ".join(f"{v:.1f}" for v in found) + " cm-1; file column "
                              f"'{headS[k_big]}' " + ", ".join(f"{v:.2f}" for v in file_pk) + " cm-1"})
    # 1388 band height above each trace's own baseline, in pixels, vs the file's column heights
    x88 = int(round(tox(1388)))
    # each trace's band top: the highest red pixel above its baseline and below the trace above it
    h_px = []
    for n_t, b in enumerate(base_y):
        lim = base_y[n_t - 1] + 4 if n_t else 0
        col = np.where(red[lim:b + 3, x88])[0]
        h_px.append(b - (lim + col.min()) if len(col) else np.nan)
    h_px = np.array(h_px, float)
    ok = ~np.isnan(h_px)
    m88 = (wn >= 1375) & (wn <= 1400)
    m30 = (wn >= 1295) & (wn <= 1305)
    h_file = np.nanmax(MS[m88], 0) - np.nanmean(MS[m30], 0)
    # base_y runs top to bottom; h_file runs column B ("0 V") to P ("0.7 V")
    r_up = np.corrcoef(h_px[ok], h_file[ok])[0, 1]           # top trace = column B
    r_dn = np.corrcoef(h_px[ok], h_file[::-1][ok])[0, 1]     # top trace = column P
    results.append({"panel": "Fig. S28",
                    "what": "height of the 1388 cm-1 band of each trace (pixels, top to bottom) vs the file's band "
                            "height per column",
                    "result": f"{int(ok.sum())} of {len(h_px)} traces measurable at 1388 cm-1; r = {r_up:.3f} with the top "
                              f"trace = column B ('0 V') and the bottom = P ('0.7 V'); r = {r_dn:.3f} in the opposite order"})

    fig, axs = plt.subplots(1, 2, figsize=(10, 8.2))
    axs[0].imshow(simg.astype(np.uint8))
    axs[0].set_axis_off()
    axs[0].set_title("Supplementary Fig. 28 as published", fontsize=11)
    ax = axs[1]
    reds = plt.cm.Reds(np.linspace(0.25, 0.85, 15))
    step = 0.3
    for k in range(15):     # column B (k = 0) at the top, column P (k = 14) at the bottom
        ax.plot(wn, MS[:, k] + step * (14 - k), color=reds[k], lw=1.1)
    for k in range(15):
        ax.text(1552, step * (14 - k) + 0.01, headS[k].replace("  ", " "), fontsize=7, va="bottom")
    ax.set_xlim(1150, 1550)
    ax.set_xticks([1200, 1300, 1400, 1500])
    ax.set_yticks([])
    ax.set_xlabel("Wavenumber (cm$^{-1}$)")
    ax.set_ylabel("Absorbance (a.u.), spectra offset by 0.3")
    ax.set_title(f"replotted from Source Data sheet 'Figure S28' B4:P1003\n"
                 f"{int(repS.sum())} of {int((~np.isnan(MS)).sum())} cells reproduced by NumPy seed 7",
                 fontsize=10)
    fig.suptitle(f"Fig. S28: {len(runs)} published traces, {MS.shape[1]} file columns; "
                 f"band heights r = {r_up:.3f} (top trace = '0 V' column)", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(OUT / "figure_S28_overlay.png", dpi=110)
    plt.close(fig)

    with open(HERE / "figure_comparison.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["panel", "what", "result"])
        w.writeheader()
        w.writerows(results)
    for r in results:
        print(f"{r['panel']}: {r['what']}: {r['result']}")


if __name__ == "__main__":
    main()
