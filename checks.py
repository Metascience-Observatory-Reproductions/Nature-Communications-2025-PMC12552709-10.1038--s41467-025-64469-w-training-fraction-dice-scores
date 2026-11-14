"""Consistency checks on the 'training fraction' table (Extended Data Fig. 9 source data) that do
not depend on the replay recipe being right, plus the null comparisons that show how specific it is.

Run:  python checks.py      (numpy; checks 8-9 also use openpyxl and sources/ if they are present)
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.reader(open(HERE / "fig9_training_fraction.csv", encoding="utf-8")))
frac = [float(x) for x in rows[0][1:]]
names = [r[0] for r in rows[1:]]
V = np.array([[float(x) for x in r[1:]] for r in rows[1:]])
L4 = names.index("vertebrae L4")
u = np.random.RandomState(2025).random_sample(728).reshape(91, 8)


def grid_dev(x):
    """distance of each value from the nearest multiple of 0.001"""
    return np.abs(x * 1000 - np.round(x * 1000)) / 1000


print("1. Remove 0.08*u (seed 2025, draw 8*row + column) from every published cell.")
dev = grid_dev(V - 0.08 * u)
print(f"   {int((dev < 1e-9).sum())} of 728 cells land on the 0.001 grid (largest distance {dev.max():.1e}).")
print("   A cell would do so by chance with probability ~2e-6 at this tolerance.")

print("2. The same test with other seeds (0-2999), scale 0.08, draw order unchanged.")
best = []
for s in range(3000):
    r = V - 0.08 * np.random.RandomState(s).random_sample(728).reshape(91, 8)
    best.append((int((grid_dev(r) < 1e-9).sum()), s))
best.sort(reverse=True)
print(f"   cells on the grid, best three seeds: {best[:3]}")
print(f"   (seed 2025: {best[0][0]}; every other seed: at most {max(b for b, s in best if s != 2025)})")

print("3. The same test with other scales b in 0.001 ... 0.300 (step 0.0005), seed 2025.")
hits = []
for b in np.arange(0.001, 0.3005, 0.0005):
    hits.append((int((grid_dev(V - b * u) < 1e-9).sum()), round(float(b), 4)))
hits.sort(reverse=True)
print(f"   best scales: {hits[:3]}; third best scale has {hits[2][0]} cells")

print("4. The same test with the stream shifted (seed 2025, offsets 1-3000).")
st = np.random.RandomState(2025).random_sample(728 + 3000)
sh = max(int((grid_dev(V - 0.08 * st[o:o + 728].reshape(91, 8)) < 1e-9).sum()) for o in range(1, 3001))
print(f"   most cells on the grid at any non-zero offset: {sh} of 728")

base = np.round((V - 0.08 * u) * 1000) / 1000
print("5. Structure of the recovered base table (published - 0.08*u, rounded to 0.001):")
print(f"   rows non-decreasing from the 30% to the 100% column: {int(np.all(np.diff(base, axis=1) >= 0, axis=1).sum())} of 91")
last = base[:, 7]
print(f"   sheet rows ordered by the 100% base, descending: {int((np.diff(last) <= 0).sum())} of 90 steps "
      f"({last[0]:.3f} down to {last[-1]:.3f})")
const = [names[i] for i in range(91) if np.ptp(base[i]) == 0]
print(f"   rows whose base is the same in all 8 columns: {const} (base {[float(base[names.index(c), 0]) for c in const]})")
print(f"   L4 base values: {base[L4].tolist()}; it sits at sheet row {L4 + 2}, between base(100%) {last[L4 - 1]:.3f} and {last[L4 + 1]:.3f}")
print(f"   all 728 published cells lie in [base, base + 0.08): {bool(np.all((V - base >= -1e-12) & (V - base < 0.08)))}")

print("6. Cells above 1.0 (a Dice score cannot exceed 1):")
for i, j in np.argwhere(V > 1):
    print(f"   {names[i]}, fraction {frac[j]:g}: {float(V[i, j])!r} = base {base[i, j]:.3f} + 0.08*u (u = {u[i, j]:.4f})")
print(f"   base values above 0.93: {int((base > 0.93).sum())} (largest {base.max():.3f}); cells below 0: {int((V < 0).sum())}")

print("7. Column means against the paper's description of the experiment.")
print("   fraction:   " + "  ".join(f"{f:>6g}" for f in frac))
print("   mean value: " + "  ".join(f"{m:6.4f}" for m in V.mean(0)))
print("   mean base:  " + "  ".join(f"{m:6.4f}" for m in base.mean(0)))
print(f"   mean of the added 0.08*u term, per column: {', '.join(f'{m:.4f}' for m in (0.08 * u).mean(0))}")
m = V.mean(0)
print(f"   change 30%->70%: {m[2] - m[0]:+.4f}; 70%->85%: {m[4] - m[2]:+.4f}; 85%->100%: {m[7] - m[4]:+.4f}")
print(f"   cells where a value is below the value at the next smaller fraction: {int((np.diff(V, axis=1) < 0).sum())} of 637")

print("8-9. Cell types and Extended Data Table 2 (need openpyxl and sources/*.xlsx):")
xl = HERE / "sources" / "41467_2025_64469_MOESM4_ESM.xlsx"
try:
    import openpyxl
    wb = openpyxl.load_workbook(xl, data_only=True)
except Exception as e:  # noqa: BLE001
    print(f"   skipped ({type(e).__name__}); place the Source Data workbook in sources/ and install openpyxl")
else:
    ws = wb["ExtendedDataFig9"]
    kinds = {}
    for r in ws.iter_rows(min_row=2, min_col=2, max_col=9):
        for c in r:
            kinds[c.data_type] = kinds.get(c.data_type, 0) + 1
    num = [c.coordinate for r in ws.iter_rows(min_row=2, min_col=2, max_col=9) for c in r if c.data_type == "n"]
    print(f"8. cell types in B2:I92 (s = text, n = number): {kinds}; the numeric cell is {num}")
    t2 = {str(r[0]).strip(): r for r in wb["ExtendedDataTable2"].iter_rows(min_row=2, values_only=True) if r[0]}
    idx = [i for i, n in enumerate(names) if n.strip() in t2]
    mp = np.array([float(t2[names[i].strip()][3]) for i in idx])
    ts = np.array([float(t2[names[i].strip()][2]) for i in idx])
    print(f"9. structures found in Extended Data Table 2: {len(idx)} of 91 (missing: "
          f"{[n for n in names if n.strip() not in t2]})")
    print(f"   100% column minus the table's MPUM Dice: mean {np.mean(V[idx, 7] - mp):+.4f}, sd {np.std(V[idx, 7] - mp):.4f}, "
          f"correlation {np.corrcoef(V[idx, 7], mp)[0, 1]:.3f}")
    print(f"   100% base minus MPUM Dice: mean {np.mean(base[idx, 7] - mp):+.4f}, sd {np.std(base[idx, 7] - mp):.4f}")
    print(f"   same for the TotalSegmentator column: mean {np.mean(V[idx, 7] - ts):+.4f}, sd {np.std(V[idx, 7] - ts):.4f}")
    print(f"   Dice in the 100% column above the table's MPUM Dice: {int((V[idx, 7] > mp).sum())} of {len(idx)}")
