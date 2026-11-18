# Reproducing data in "Modality-projection universal model for comprehensive full-body medical imaging segmentation" with a random number generator

**Summary**

- All **728 cells** of the Source Data sheet `ExtendedDataFig9` (91 anatomical structures × 8 training-data fractions, 0.3 to 1) equal `base + 0.08 × u`, where `u` is NumPy's legacy random stream seeded with 2025, drawn row by row (`np.random.seed(2025); u = np.random.rand(91, 8)`).
- For one row, **'vertebrae L4' (8 cells)**, the recipe needs only two round numbers: `0.867 + 0.08 × u`, draws 304-311. For the other 720 cells the `base` is a table of 3-decimal values that the paper does not publish; it was recovered from the cells themselves, and after removing `0.08 × u` every one of the 720 lands on the 0.001 grid to within 2.2 × 10⁻¹⁶.
- The paper describes these numbers as the result of "controlled experiments to assess the impact of training volume on model performance". It does not say they were simulated or drawn at random; the only random elements it discloses are training augmentations.
- Two cells exceed 1.0 (1.0040 and 1.0033), which a Dice score cannot do; both are `base + 0.08 × u` with `u` above 0.98.

## Paper

Chen Y., Gao L., Gao Y., Wang R., Lian J., Meng X., Duan Y., Chai L., Han H., Cheng Z., Xie Z. "Modality-projection universal model for comprehensive full-body medical imaging segmentation." *Nature Communications* 2025; 16: 9423. [doi:10.1038/s41467-025-64469-w](https://doi.org/10.1038/s41467-025-64469-w) · [Europe PMC](https://europepmc.org/article/PMC/PMC12552709).

## Dataset

The Source Data workbook (`41467_2025_64469_MOESM4_ESM.xlsx`) has a sheet `ExtendedDataFig9` with 91 structure names in column A and eight columns headed 0.3, 0.5, 0.7, 0.8, 0.85, 0.9, 0.95 and 1. `fig9_training_fraction.csv` transcribes it. 727 cells are stored as text with 15-17 significant digits and one (B26, 'autochthon left', 0.3) as a number.

What the paper says about the experiment (Results, "Ablation study"): "We also conducted controlled experiments to assess the impact of training volume on model performance. As shown in Supplementary Fig. 7, the results indicate that segmentation accuracy improves steadily when increasing the dataset size from 30% to 70%, with gains beginning to plateau between 70% and 85%, and nearing saturation at 100%." The Discussion ("High annotation density compensates for subject volume") adds: "Supplementary Fig. 9 illustrates that even with 30% of the dataset, our model achieves strong segmentation performance, which improves until performance saturates around 85% of the training data." Figure captions end "Source data are provided as a Source Data file." and the Code availability section says "Source data are provided with this paper." The article text does not mention Extended Data Fig. 9, and its legend is not in the Europe PMC XML, so the link between this sheet and those two sentences rests on the sheet's contents (training fractions of 30% to 100%, one Dice-like score per structure).

## Finding

```python
import numpy as np
np.random.seed(2025)
u = np.random.rand(91, 8)          # 728 draws, row-major: u[i, j] is draw 8*i + j
published = base + 0.08 * u        # base: 91 x 8 table of 3-decimal values
# row 'vertebrae L4' (i = 38): base = 0.867 in all eight columns
```

- The added term is uniform on [0, 0.08), so each published cell lies in `[base, base + 0.08)` (true for all 728).
- Draws are used in sheet order with no gaps: row `i` takes stream positions `8i` to `8i + 7`. The detector's own hit is the L4 block at positions 304-311 (`304 = 8 × 38`).
- The recovered base is non-decreasing from the 30% to the 100% column in all 91 rows, and the rows are ordered by their 100% base from 0.928 down to 0.743 with no exception. 'vertebrae L4' is the only row with the same base in all eight columns, so it has no upward trend.
- The base is on a 0.001 grid: `round(published − 0.08u, 3)`. Other seeds, other scales and shifted stream positions leave at most 1 of 728 cells on the grid (checks 2-4).
- The base table is an inference. `replay.py` uses it from `inferred_base_grid.csv`; the substantive test is that the published cells agree with `base + 0.08u` to about 1e-16. For the 8 L4 cells nothing is inferred.
- The paper does not say these values were simulated or randomly perturbed.

Run `python replay.py` (NumPy only). It writes `compare.csv` and exits non-zero on any mismatch. Its last line:

```
728 of 728 cells reproduced (8 with a stated recipe, 720 with the inferred 0.001-grid base).
```

357 of the 728 cells are identical to the last bit; the rest differ by 1.1 × 10⁻¹⁶ or 2.2 × 10⁻¹⁶.

## Published vs generated values

Three of the 91 rows (first, 'vertebrae L4', last), from `compare.csv`; the other rows are there. Values shown to 10 decimals.

<table>
<tr><th rowspan="2">sheet row, structure</th><th rowspan="2"></th><th colspan="8">fraction of the training data</th></tr>
<tr><th>0.3</th><th>0.5</th><th>0.7</th><th>0.8</th><th>0.85</th><th>0.9</th><th>0.95</th><th>1</th></tr>
<tr><td rowspan="2">2, lung upper lobe left</td><td>published</td><td>0.8398390531</td><td>0.9550281362</td><td>0.9586084512</td><td>0.9326454531</td><td>0.9580588437</td><td>0.9476077148</td><td>0.9805894068</td><td>0.9674093550</td></tr>
<tr><td>generated</td><td>0.8398390531</td><td>0.9550281362</td><td>0.9586084512</td><td>0.9326454531</td><td>0.9580588437</td><td>0.9476077148</td><td>0.9805894068</td><td>0.9674093550</td></tr>
<tr><td rowspan="2">40, vertebrae L4</td><td>published</td><td>0.9142113853</td><td>0.9194222479</td><td>0.8884988077</td><td>0.9169306550</td><td>0.9465660402</td><td>0.8997927064</td><td>0.9428579629</td><td>0.9047557302</td></tr>
<tr><td>generated</td><td>0.9142113853</td><td>0.9194222479</td><td>0.8884988077</td><td>0.9169306550</td><td>0.9465660402</td><td>0.8997927064</td><td>0.9428579629</td><td>0.9047557302</td></tr>
<tr><td rowspan="2">92, adrenal gland right</td><td>published</td><td>0.6465849240</td><td>0.6882494802</td><td>0.7303721355</td><td>0.7451383859</td><td>0.7480609367</td><td>0.8089574500</td><td>0.7548638076</td><td>0.8106752633</td></tr>
<tr><td>generated</td><td>0.6465849240</td><td>0.6882494802</td><td>0.7303721355</td><td>0.7451383859</td><td>0.7480609367</td><td>0.8089574500</td><td>0.7548638076</td><td>0.8106752633</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The 0.001 grid.** Removing `0.08 × u` puts 728 of 728 cells on a 0.001 grid (largest distance 1.1 × 10⁻¹⁶). By chance a cell does so with probability about 2 × 10⁻⁶ at the 1e-9 tolerance used.
2. **Only seed 2025 does it.** Seeds 0-2999 with the same recipe: seed 2025 gives 728 cells, every other seed at most 1.
3. **Only the scale 0.08 does it.** Scales 0.001 to 0.300 in steps of 0.0005: 728 cells at 0.08, none at the third best scale.
4. **Only this stream position does it.** Shifting the seed-2025 stream by 1-3000 draws leaves at most 1 cell on the grid.
5. **Structure of the base.** Non-decreasing along all 91 rows; ordered by the 100% value in all 90 steps; 'vertebrae L4' (base 0.867, between its neighbours' 0.868 and 0.864) is the only constant row.
6. **Dice above 1.** 'femur right' at 0.9 (1.0040026328687852 = 0.925 + 0.08 × 0.9875) and 'kidney left' at 1 (1.003271875099663 = 0.924 + 0.08 × 0.9909).
7. **Column means.** 0.7938, 0.8285, 0.8576, 0.8727, 0.8758, 0.8897, 0.8899, 0.8940 for fractions 0.3 to 1: +0.0639 from 30% to 70%, +0.0181 from 70% to 85%, +0.0182 from 85% to 100%. The base alone has means 0.7561 to 0.8544; the added term contributes 0.035-0.043 to every column. In 243 of 637 adjacent pairs the value falls as the fraction rises.
8. **Cell types.** 727 text cells and one numeric cell (B26).
9. **Relation to Extended Data Table 2 (sheet `ExtendedDataTable2`, same workbook).** For the 87 structures found there, the 100% column minus the MPUM Dice has mean −0.0063 (sd 0.0277, correlation 0.834); the 100% base minus MPUM Dice has mean −0.0459 (sd 0.0129). 34 of 87 cells in the 100% column exceed the table's MPUM Dice. Four structures (rib right 4, rib right 5, portal vein and splenic vein, rib left 11) are not in the table.

## Not explained

- **Where the base table comes from.** Its 3-decimal values, non-decreasing along each row and sorted by the 100% column, could be rounded results of training runs, a hand-made curve, or another generated array. Nothing here identifies which.
- **Why `0.08 × u` is added.** The paper mentions no noise or jitter step for this experiment.
- **Whether the published figure plots these cells.** Extended Data Fig. 9 and Supplementary Fig. 7 / 9 are not in the files fetched, so the figure was not compared.
- **The numeric cell B26.** It is the only numeric cell in the block; it also equals `base + 0.08u`.
- **Other sheets.** No generator was found in the other sheets that could be screened (`screen/README.txt`): Figure2, Figure3b, Extended Data Table 2, the first 35 p-values of ExtendedDataFig3, the 798 volumes of ExtendedDataFig1 and the 30 values of ExtendedDataFig7. This is not a statement about the 1,048,576-row sheets ExtendedDataFig2 and ExtendedDataFig10 or the rest of ExtendedDataFig3, which were not screened.

## Open checks

- Obtain Extended Data Fig. 9 and its legend, and Supplementary Figs. 7 and 9, and compare the plotted curves with `compare.csv`.
- Ask what the sheet is meant to hold: whole-set test Dice per structure from retrained models, or something else.
- The repository code cited in the paper ("Code availability", GitHub `YixinChen-AI/MPUM`) was not fetched.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the Source Data file.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2025_64469_MOESM4_ESM.xlsx [ExtendedDataFig9], row 'vertebrae L4' | `np.random.seed(2025)`, then `0.867 + 0.08 * np.random.random_sample(312)` | `rng(2025)`, then `0.867 + 0.08 * rand(312, 1)` | 304–311 | 8 of 8 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `fig9_training_fraction.csv` | the published sheet `ExtendedDataFig9`, transcribed (cell text kept) |
| `inferred_base_grid.csv` | the 3-decimal base recovered from the published cells (not published); L4 row is the stated 0.867 |
| `replay.py` | regenerates all 728 cells with NumPy and compares them; writes `compare.csv`; exits non-zero on any mismatch |
| `compare.csv` | published, generated and difference for every cell |
| `checks.py` | the null comparisons and structure checks quoted above |
| `screen/` | `rngdetect` screen outputs for the other tables of the workbook |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py          # checks 8-9 also need openpyxl and sources/41467_2025_64469_MOESM4_ESM.xlsx
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "Zhaoheng Xie discloses support for the research of this work from the Natural Science Foundation of China (62394311 [Z.X.], 62394310 [Z.X.]), Beijing Natural Science Foundation (Z210008 [Z.X.]), National Biomedical Imaging Facility Grant [Z.X.], and from the startup funds of Peking University Health Science Center [Z.X.]. Rui Wang discloses support for the research of this work from the Youth Fund of the National Natural Science Foundation of China (62301245 [R.W.]) and from the Guangdong Basic and Applied Basic Research Foundation (2022A1515110674 [R.W.]). Xiangxi Meng discloses support for this work from Peking University Clinical Medicine Plus X - Young Scholars Project."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
