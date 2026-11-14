"""Regenerate the 'training fraction' table of Extended Data Fig. 9 (Source Data file of PMC12552709)
from NumPy's legacy random stream, seed 2025.

Paper: Chen Y., Gao L., Gao Y., Wang R., Lian J., Meng X., Duan Y., Chai L., Han H., Cheng Z.,
Xie Z. "Modality-projection universal model for comprehensive full-body medical imaging
segmentation." Nature Communications 2025; 16: 9423. https://doi.org/10.1038/s41467-025-64469-w

Source data: 41467_2025_64469_MOESM4_ESM.xlsx, sheet "ExtendedDataFig9" (91 structures x 8 training
fractions 0.3 ... 1), transcribed to fig9_training_fraction.csv.

The recipe, for sheet data row i (0-based) and fraction column j (0-based):

    np.random.seed(2025); u = np.random.rand(91, 8)         # 728 draws, row by row
    published[i, j] = base[i, j] + 0.08 * u[i, j]

* Row 'vertebrae L4' (i = 38, draws 304-311): base = 0.867 in all eight columns. This is the block
  the detector found, and it needs nothing but the two round numbers 0.867 and 0.08.
* The other 90 rows: base is a table on a 0.001 grid, stored in inferred_base_grid.csv. That table
  is NOT published; it was obtained as round(published - 0.08 * u, 3). What is tested here is
  that after removing 0.08*u every one of the 720 cells lands on the 0.001 grid to within 1e-12
  (a random offset would land there with probability about 2e-9 per cell).

Run:  python replay.py      (needs only numpy; exits non-zero if any cell fails)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOL = 1e-12          # published values carry 15-17 significant digits; a hit is within ~2e-16
L4 = 38              # data row index of 'vertebrae L4' (sheet row 40)

# --- the generating recipe -------------------------------------------------------------------
np.random.seed(2025)
u = np.random.rand(91, 8)           # same doubles as np.random.RandomState(2025).random_sample(728)

# --- published values ------------------------------------------------------------------------
pub_rows = list(csv.reader(open(HERE / "fig9_training_fraction.csv", encoding="utf-8")))
header, pub_rows = pub_rows[0], pub_rows[1:]
names = [r[0] for r in pub_rows]
pub = np.array([[float(x) for x in r[1:]] for r in pub_rows])
assert pub.shape == (91, 8), pub.shape

# --- the base table --------------------------------------------------------------------------
base = np.array([[float(x) for x in r[3:]] for r in csv.reader(open(HERE / "inferred_base_grid.csv"))][1:])
assert base.shape == (91, 8)
base[L4, :] = 0.867                 # the one row with a stated recipe
on_grid = np.abs(base * 1000 - np.round(base * 1000)) < 1e-9

gen = base + 0.08 * u
d = pub - gen

out = []
for i in range(91):
    rec = {"sheet_row": i + 2, "structure": names[i], "first_draw": 8 * i,
           "basis": "recipe 0.867 + 0.08*u" if i == L4 else "inferred 0.001-grid base + 0.08*u"}
    for j in range(8):
        col = header[j + 1]
        rec[f"{col}_published"] = repr(float(pub[i, j]))
        rec[f"{col}_generated"] = repr(float(gen[i, j]))
        rec[f"{col}_diff"] = "0" if d[i, j] == 0 else f"{d[i, j]:.2e}"
    out.append(rec)
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

ok = (np.abs(d) <= TOL) & on_grid
ok_l4 = ok[L4].sum()
ok_rest = ok.sum() - ok_l4
print("row 'vertebrae L4' (sheet row 40), 0.867 + 0.08*u[304:312]: "
      f"{ok_l4} of 8 cells equal the generated value (max |diff| {np.abs(d[L4]).max():.1e})")
rest = np.ones(91, bool)
rest[L4] = False
print("other 90 rows, inferred 0.001-grid base + 0.08*u[8*i + j]: "
      f"{ok_rest} of {rest.sum() * 8} cells equal the generated value (max |diff| {np.abs(d[rest]).max():.1e})")
print(f"cells identical to the last bit: {int((d == 0).sum())} of 728")
print("\nfirst rows, published vs generated:")
for i in (0, L4, 90):
    print(f"  {names[i]:<22} {pub[i, 0]:.12f}  {gen[i, 0]:.12f}   ...   {pub[i, 7]:.12f}  {gen[i, 7]:.12f}")
n_ok = int(ok.sum())
print(f"\n{n_ok} of 728 cells reproduced (8 with a stated recipe, {ok_rest} with the inferred 0.001-grid base).")
sys.exit(0 if n_ok == 728 else 1)
