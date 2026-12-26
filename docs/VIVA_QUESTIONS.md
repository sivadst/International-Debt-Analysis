# Viva practice

## Pandas and the source

1. **What is a DataFrame?** A table with labeled rows and columns that can have different types.
2. **What does read_csv do?** It parses delimited records into a DataFrame.
3. **Why read strings first?** It preserves identifiers and numeric tokens until the code validates them.
4. **What is an encoding?** The rule mapping file bytes to characters. These files needed Windows-1252 decoding.
5. **Why disable default NA parsing?** Literal code-like text should not silently become missing.
6. **How do you normalize identifiers?** Strip padding and validate the complete code against the expected format.
7. **What is a duplicate here?** A repeated country, area and series key in the wide data. The long key also includes year.
8. **What if repeated keys disagree?** Stop and inspect the conflict. Selecting the first amount could lose information.
9. **What were the five rejected lines?** Three blank records and two export footer records without valid keys.
10. **What makes the original file wide?** Each year has its own column.
11. **What does melt do?** It keeps identifier columns and turns year headings and amounts into rows.
12. **Why use long format?** A year filter and an index can serve every reporting period.
13. **How is missingness measured?** Divide blank annual cells by valid keys multiplied by year columns.
14. **Why preserve a zero?** It reports an actual amount and contributes to the reporter count.
15. **Why allow negative amounts?** Net flows can be negative when repayments exceed new disbursements.
16. **Why Decimal?** It represents base-ten values directly, including amounts written in scientific notation.
17. **What does a checksum show?** A changed digest identifies different file bytes. It does not validate a financial interpretation.
18. **What does groupby do?** It splits records by a key so each group can be summarized separately.
19. **Why extract the final parenthesis?** Series labels often contain other parentheses describing units and sectors.
20. **Why retain earlier footnotes?** They provide source context even when the related annual observation falls outside the extract.

## MySQL

21. **What is normalization?** Store reusable entity descriptions once and reference them by keys.
22. **What is a primary key?** A non-null identifier that distinguishes every row.
23. **What is a foreign key?** A constraint requiring a matching parent row.
24. **Why a composite key?** A country can report many indicators, periods and counterpart areas.
25. **How does an inner join work?** It retains matches on both sides. The stock view uses it to obtain country classification.
26. **When is an outer join useful?** The Pandas codebook merge preserves unmatched entries on either side.
27. **What does GROUP BY return?** One summary row per group when used with aggregate expressions.
28. **WHERE or HAVING?** WHERE filters records before grouping. HAVING filters the resulting groups.
29. **What is a CTE?** A named intermediate result available to one statement.
30. **What is a window function?** It calculates across related rows while retaining each individual row.
31. **How do DENSE_RANK and ROW_NUMBER differ?** Dense rank shares positions across ties. Row number gives each row a unique position.
32. **What is a view?** A stored query that exposes its results like a table.
33. **Why index indicator, area and year?** This is the filter order for a common annual cross-section.
34. **What is a transaction?** A set of changes that commits together or rolls back on failure.
35. **How is loading idempotent?** Replace the same project rows in one transaction and check counts before committing.
36. **How does Python connect?** MySQL Connector/Python opens a configured connection, executes through a cursor and closes both afterward.
37. **Why bind parameters?** The driver treats inputs as values. Only predefined SQL is available in the app.
38. **Why batch inserts?** They reduce client-server round trips without building one enormous statement.
39. **Why 577 indicator rows?** There are 576 main-file codes plus one metadata-only code.
40. **How do you validate SQL?** Compute answers independently from the wide CSV and compare all rows, fields and ranks.

## Dashboard and finance

41. **What happens when a widget changes?** Streamlit reruns the script with the new state. Cached lookups avoid repeated reads.
42. **Why a horizontal ranking chart?** It accommodates long labels and makes ordering easy to see.
43. **Why a line chart?** Consecutive annual points show direction. Gaps indicate unavailable observations.
44. **Why two modes?** MySQL supports live SQL. Local mode can show the same observations and clearly labeled exports offline.
45. **What is the headline indicator?** DT.DOD.DECT.CD, total external debt stock in current USD.
46. **What is WLD?** The counterpart area. It does not mean that the sample contains every borrower.
47. **How is stock different from flow?** A balance is measured at a point in time. A flow covers activity over a period.
48. **Why exclude regional rows?** They already represent members and would count overlapping exposure twice.
49. **Why avoid adding percentages?** Each ratio has its own denominator. An aggregate requires a valid combined numerator and denominator.
50. **How is the annual change calculated?** Divide by the previous year’s nonzero balance, subtract one and multiply by 100.
51. **Why stop at 2024?** It is the last observed total stock year in this release. Later values are restricted to selected flow families.
52. **What does the 54.22% finding mean?** Five economies accounted for that share of the combined 2024 sample balance.
53. **Does high stock imply default risk?** No. Income, liquidity, maturity, exchange rates and servicing capacity also matter.
54. **What is the main limitation?** Coverage varies and the data are nominal, rounded in places and specific to one release.
55. **Why can Q27 use a running total?** Each step adds a different economy in the same year, so balances are counted once.
