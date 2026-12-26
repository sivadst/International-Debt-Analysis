# Measuring external debt

## What does the headline mean?

For year *t*, select **DT.DOD.DECT.CD**, counterpart WLD and individual reporting economies. Sum at most one observation per economy. Report the count alongside the total. Regional and income figures use the same rule restricted to group members. This is external debt owed by residents to nonresidents, including private borrowers. It cannot be read as government debt alone.

The main CSV footer reads “Last Updated: 12/03/2025”. The [World Bank release of 3 December 2025](https://www.worldbank.org/en/news/press-release/2025/12/03/developing-countries-debt-outflows-hit-50-year-high-during-2022-2024) describes end-2024 balances. In the file both the last observed total stock and latest annual footnote are 2024. Only AMT, DIS, INT and TDS continue beyond it. The [IDS FAQ](https://www.worldbank.org/en/programs/debt-statistics/faq) distinguishes projected future service from recorded service. We retain all 98,111 observations for 2025–2032, label the period forward or unverified, and exclude it from historical analysis. The PDF link mentions January 2022. The supplied files have a later release date and take precedence for the calculations. A later World Bank release must be reviewed separately.

## Cleaning and reconciliation

Read text before converting numbers. Normalize headings and strip surrounding whitespace. Exclude incomplete keys and reject conflicting duplicate keys. Exact repeats can be reduced to one. Extract only the final parenthesized code in references, and check both year tokens agree. A valid region marks a member in this snapshot. The 14 blank-region rows are named groups. Ethiopia has a valid region and a blank income category, so we use “Unclassified” in income reports.

| Check | Result |
|---|---:|
| Wide source | 62,983 × 39 |
| Blank lines and footer records | 5 |
| Duplicate valid keys | 0 |
| Wide records × years | 62,978 × 33 |
| Potential annual cells | 2,078,274 |
| Observed facts | 1,345,046 |
| Blanks omitted | 733,228 (35.28062%) |
| Invalid amounts | 0 |

Melt puts each year in its own row. Blank cells never enter the observed table. A malformed, nonfinite or unrepresentable amount halts the pipeline. Keep signed decimal values and genuine zeros. Never inflate the precision of a value written in scientific notation. The original tokens remain in the source archive.

The main file contains 576 codes. Of these, 573 have a metadata match. DT.DOD.DIMF.US.CD, DT.INT.DIMF.US.CD and DT.INT.DSDR.CD lack metadata. DT.NFL.NEBR.CD occurs only in metadata, giving 577 dimension rows. All 375 country-series notes match a wide key. Of 2,673 footnotes, 1,047 lack an observed fact, including 871 before 2000. Keep all notes without manufacturing observations.

## Financial controls

- A balance measures an instant. A flow covers a period. One year’s interest or service never increases the stock total by addition. Never add annual balances to measure borrowing.
- The classifier uses the series family, label, suffix and metadata method. Percentages, maturities, reserve months, per-capita figures and population are distinct units. Only a current-dollar stock with a compatible metadata sum method is approved for pooling across economies. An unmatched definition stays blank.
- Component questions compare PPG bilateral (BLAT), multilateral (MLAT), bondholders (PBND), banks (PCBK) and other private creditors (PROP), plus private nonguaranteed long-term (DPNG), short-term (DSTC) and IMF credit including SDR allocations (DIMF). Each uses DT.DOD.*.CD. We exclude parent totals, duplicate sector breakdowns and separate SDR components. Coverage differs, so no component sum substitutes for the published total.
- Country share = 100 × country stock / combined reported stock. Annual change = 100 × (current / previous − 1). Omit changes after gaps or a zero base. Suppress combined changes when the reporting set differs. A time-series mean describes average available balances, not cumulative debt.
- The running figure in Q27 is a concentration measure within one year. Q26 thresholds are illustrative size bands. They convey no credit rating. Comparisons use current USD and snapshot group assignments. They do not adjust for exchange rates, inflation, population or historical changes to classification.

## Checks and refresh

Run the cleaning module, loader, notebook, validation and tests in that order. Restart Streamlit to invalidate cached series after a refresh. The acceptance tests deliberately anchor this release to the independent supplied benchmarks. Reconcile any future change before updating those tests or reusing the saved SQL outputs.
