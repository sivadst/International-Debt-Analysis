# International Debt Analysis System
**Selvasiva S · GUVI capstone · Finance analytics**

## Abstract

This project turns five World Bank International Debt Statistics extracts into a reproducible annual database and an interactive reporting tool. The source mixes stocks, flows, percentages, counts and loan terms. A single sum of its value field would have no consistent unit. We instead measure the year-end external debt of reporting economies and investigate other series separately. The 2024 sample of 120 economies held approximately USD 8.940 trillion.

## Problem and objectives

An analyst needs to compare debt exposure across borrowers without counting the same debts multiple times. Four objectives guide the implementation.

1. Retain the original records and explain every exclusion.
2. Establish one comparable balance per economy and year.
3. Make the 30 GUVI questions reproducible in MySQL and testable independently.
4. Provide an interface for examining the numbers, definitions, caveats and query results together.

## Processing and design

The original CSVs are stored unchanged in a compressed archive. A Pandas ingestion step validates identifiers and amounts, separates metadata and creates observed annual facts. See [the dictionary](DATA_DICTIONARY.md) for fields and [the methodology](METHODOLOGY.md) for the calculation policy. The project uses a relational design because many observations reuse the same country and series definitions. Four fields identify an observation. Duplicating long definitions in 1.35 million rows would waste space and allow inconsistent updates.

### Module guide

| File | Inputs and operation | Output and how to explain it |
|---|---|---|
| src/data_cleaning.py | Reads the five files, normalizes keys, validates references, melts annual columns and parses decimals. | Produces CSVs and audit evidence. “I keep every reported amount and account for every blank.” |
| src/database_connection.py | Reads the project environment and opens short-lived authenticated connections. | Returns query rows as DataFrames. “Values are bound separately from the SQL statement.” |
| src/data_insertion.py | Reads dimensions and batches of annual rows, creates the database, tables and views, and replaces the six project tables’ contents in dependency order. | Populates MySQL. “I load parents before children and check each count before committing.” |
| src/analysis.py | Reads a single series from MySQL or a compressed CSV and applies economy, area and time filters. Loads only predefined question statements. | Returns comparable observations and rankings. “I check the unit and reporting year before making comparisons.” |
| src/validation.py | Independently groups the wide source, computes expected answers and compares every field to MySQL. | Saves the 30 tables and verification log. “I can demonstrate how the SQL answer follows from the original cells.” |
| dashboard/app.py | Shares the chosen mode and year across seven Streamlit pages. Caches small dimension and series reads for ten minutes. | Renders controls, reports, definitions and downloads. “The source label tells you whether SQL executes now.” |
| dashboard/charts.py | Accepts already scoped data. Formats values, draws Plotly comparisons and uses Altair for local map geometry. | Provides labeled charts and CSV downloads. “Gaps break lines and missing values do not become zero.” |
| notebooks/execute.py | Starts a Jupyter kernel in the active interpreter and executes the notebook from the beginning. | Writes a validated notebook only after all cells succeed. “The file contains its calculations and their actual outputs.” |

### Data integrity and performance

InnoDB enforces unique composite keys and foreign keys. The loader changes rows in a transaction after schema initialization. DDL is separate because MySQL commits schema changes implicitly. Use a dedicated database. A second load replaces the same records instead of appending. The application requests one series per lookup. SQL filtering, a covering index and per-series CSV partitions keep ordinary dashboard interactions independent of the full table size. Counts over the full extract intentionally inspect more rows.

## Analysis and findings

Pandas and MySQL agreed on the sample total and ranking. The first five economies held 54.22% of reported stock. The median was much lower than the mean, so a single average obscures the skew. Regional comparisons are built from members. [The EDA report](EDA_REPORT.md) relates these findings to coverage, changes over time and the India profile. [The SQL workbook](SQL_EXPLANATION.md) records parameters, interpretations and outputs.

## Evaluation and conclusion

The pipeline reconciles 62,978 valid wide keys to 2,078,274 possible annual cells. The automated checks cover cleaning, classification, decimal amounts, SQL parity, foreign keys, repeated ingestion and the two access modes. Browser checks verify rendering and downloads. [The evidence matrix](COVERAGE.md) maps each requirement to the implementation.

The analysis measures nominal exposure, not repayment capacity. Changes in exchange rates, sample composition and rounding can affect results. Missing series definitions remain missing. The extract is suitable for explaining historical distribution and concentration, with future-period entries isolated from historical stock reporting. It cannot support a claim about all economies worldwide.
