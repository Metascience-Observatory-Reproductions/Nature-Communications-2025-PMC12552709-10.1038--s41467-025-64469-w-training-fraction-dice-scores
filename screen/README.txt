rngdetect screen output (CPU, --jobs 1, default index) for tables built from the Source Data workbook.
fig9_cols.csv         the 8 columns of sheet ExtendedDataFig9 (91 values each) -> one hit: row 'vertebrae L4',
                      numpy_legacy:uniform seed 2025, stream positions 304-311, 0.867 + 0.08*u
other_sheets.csv      columns of Extended Data Table 2 (8 numeric columns), Figure2 (Dice, surface Dice),
                      ExtendedDataFig7 (flat and per-GPU rows), Figure3b, the first 35 p-values of
                      ExtendedDataFig3, and the 798 volumes of ExtendedDataFig1 -> no hit (clean)
*.screen.json         the raw output of `python -m rngdetect.cli screen <csv> --jobs 1`
