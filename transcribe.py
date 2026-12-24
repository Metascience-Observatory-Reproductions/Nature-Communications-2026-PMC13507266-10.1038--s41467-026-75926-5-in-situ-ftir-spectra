"""Transcribe the Fig. 3h and Supplementary Fig. 28 blocks of the Source Data workbook
(41467_2026_75926_MOESM6_ESM.xlsx) into source_data_fig3h_figS28.csv.

Reads sources/41467_2026_75926_MOESM6_ESM.xlsx (the Source Data file, downloaded from the
PMC Open Access bucket; not committed). Every cell of the two blocks is kept, in sheet order:
the wavenumber column and the 15 absorbance columns, with the sheet's own headers.

Output columns: sheet, cell, row, column, quantity, header, value, cell_text
  quantity = "wavenumber" or "absorbance"; header = the column's potential label as printed
  (Fig. 3h: 0.7 ... 0 in row 2; Fig. S28: "0 V" ... "0.7 V" in row 2).
"""

import csv
from pathlib import Path

import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter

HERE = Path(__file__).resolve().parent
XLSX = HERE / "sources" / "41467_2026_75926_MOESM6_ESM.xlsx"
OUT = HERE / "source_data_fig3h_figS28.csv"

# (sheet, first column = wavenumber, header row, first data row)
BLOCKS = [("Figure 3", "CP", 2, 4), ("Figure S28", "A", 2, 4)]


def main():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    rows_out = []
    for sheet, first_col, header_row, first_row in BLOCKS:
        ws = wb[sheet]
        c0 = column_index_from_string(first_col)
        for r in range(first_row, ws.max_row + 1):
            wn = ws.cell(r, c0).value
            if wn is None:
                break
            for j in range(16):
                col = c0 + j
                v = ws.cell(r, col).value
                if v is None:
                    continue
                letter = get_column_letter(col)
                if j == 0:
                    quantity, header = "wavenumber", "Wavenumber (cm-1)"
                else:
                    quantity, header = "absorbance", str(ws.cell(header_row, col).value)
                rows_out.append({
                    "sheet": sheet, "cell": f"{letter}{r}", "row": r, "column": letter,
                    "quantity": quantity, "header": header, "value": repr(float(v)),
                    "cell_text": str(v),
                })
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)
    print(f"wrote {OUT.name}: {len(rows_out)} cells")

    # Fig. 3m-o (DEMS traces), sheet "Figure 3", columns HA-HW: kept whole, wide, for
    # dems_stream_check.py. Column names: <material>_<m/z header>, from rows 2 and 1.
    ws = wb["Figure 3"]
    out = []
    names = []
    groups = [("HA", "PSFZM"), ("HI", "PSFZ"), ("HQ", "PSFM")]
    for first, material in groups:
        c0 = column_index_from_string(first)
        if not names:
            names.append("Time (min)")
        for j in range(1, 7):
            names.append(f"{material} {ws.cell(2, c0 + j).value}")
    for r in range(4, ws.max_row + 1):
        if ws.cell(r, column_index_from_string("HA")).value is None:
            break
        row = [repr(float(ws.cell(r, column_index_from_string("HA")).value))]
        for first, _ in groups:
            c0 = column_index_from_string(first)
            row += [str(ws.cell(r, c0 + j).value) for j in range(1, 7)]
        out.append(row)
    with open(HERE / "source_data_fig3m_o_dems.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(names)
        w.writerows(out)
    print(f"wrote source_data_fig3m_o_dems.csv: {len(out)} rows x {len(names)} columns")


if __name__ == "__main__":
    main()
