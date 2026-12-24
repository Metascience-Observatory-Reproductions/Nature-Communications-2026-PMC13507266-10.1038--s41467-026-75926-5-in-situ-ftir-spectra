"""Print the README's published-vs-generated tables from compare.csv (run replay.py first)."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = {(r["sheet"], r["cell"]): r for r in csv.DictReader(open(HERE / "compare.csv"))}
wn = {r["cell"][len(r["cell"].rstrip("0123456789")):]: r["published"]
      for r in rows.values() if r["sheet"] == "Figure S28" and r["quantity"] == "wavenumber"}


def table(sheet, cols, rws):
    heads = [rows[(sheet, f"{c}{rws[0]}")]["header"] for c in cols]
    out = ["<table>", "<tr><th rowspan=2>row</th><th rowspan=2>Wavenumber (cm-1)</th>"
           + "".join(f"<th colspan=2>{c}: {h}</th>" for c, h in zip(cols, heads)) + "</tr>",
           "<tr>" + "<th>published</th><th>generated</th>" * len(cols) + "</tr>"]
    for i, r in enumerate(rws):
        if r is None:
            out.append(f"<tr><td colspan={2 + 2 * len(cols)}>rows in between: see compare.csv</td></tr>")
            continue
        cells = "".join(f"<td>{rows[(sheet, f'{c}{r}')]['published']}</td>"
                        f"<td>{float(rows[(sheet, f'{c}{r}')]['generated']):.5f}</td>" for c in cols)
        out.append(f"<tr><td>{r}</td><td>{wn[str(r)]}</td>{cells}</tr>")
    out.append("</table>")
    return "\n".join(out)


print("Fig. S28 (sheet 'Figure S28'):\n")
print(table("Figure S28", ["B", "H", "L", "P"], [4, 5, 6, 390, 391, None, 1001, 1002, 1003]))
print("\nFig. 3h (sheet 'Figure 3'):\n")
print(table("Figure 3", ["CQ", "CW", "DA", "DE"], [4, 5, 390, 391, None, 878, 879]))
