# GUVI requirement coverage

The seven-page brief is organized below by approach, results, evaluation criteria and required deliverables. Repeated criteria share a row. The 30 questions retain the brief’s wording. [Verification record](VALIDATION.md) identifies the local test environment. A pass applies to this snapshot only.

| Requirement | Implementation | Status | Method and evidence | Limitation |
|---|---|---|---|---|
| CSV collection and original files | data/ids.zip | Passed | [Checksums](../data/reports/audit.json) and byte identity tests | Supplied release only |
| CSV to Pandas, dimensions, columns and types | src/data_cleaning.py | Passed | [Notebook](../notebooks/eda.ipynb) sections 1–3 | Windows-1252 fallback |
| Missing values and duplicate records | clean_wide, unique, melt | Passed | [Annual counts](../data/reports/coverage.csv) and duplicate conflict tests | Blanks omitted from facts |
| Filter relevant columns, convert types, standardize identifiers | read_source, number, notes | Passed | [Tests](../tests/test_pipeline.py) and [rejected rows](../data/reports/rejected.csv) | Unsupported tokens stop a refresh |
| Cleaned CSV or DataFrame deliverable | data/processed/debt_data.zip | Passed | Two matching builds and 1,345,046 MySQL rows | Generated locally |
| Country distribution, top and bottom borrowers | src/analysis.py | Passed | [Ranking](../data/reports/results/Q20.csv) and Q16 | Only reporters |
| Indicator distribution and comparisons | component_stock and notebook sections 4 and 8 | Passed | [Q14](../data/reports/results/Q14.csv) | Reporters differ |
| Statistical summaries, relationships and patterns | notebooks/eda.ipynb | Passed | Descriptive statistics, fixed reporters and peer trends | Descriptive, no causal claims |
| Database creation, normalization, PKs and FKs | sql/schema.sql, src/data_insertion.py | Passed | [Duplicate and missing-parent tests](../tests/test_mysql.py) | Dedicated MySQL 8 database |
| Python to MySQL integration and accurate insertion | src/database_connection.py, src/data_insertion.py | Passed | Verified table counts, reloaded and compared results | Requires local credentials |
| SQL joins, aggregations, optimization and performance | sql/views.sql, ix_indicator_year | Passed | EXPLAIN on the 2024 stock lookup and 30 live executions | No concurrency benchmark |
| 30 analytical queries | sql/*_queries.sql | Passed | [Per-question verification](../data/reports/verification.csv) and table below | [Interpretations](SQL_EXPLANATION.md) |
| Visualization with Plotly and Matplotlib | dashboard/charts.py, notebooks/eda.ipynb | Passed | Seven embedded notebook plots and [screens](screens/) | Natural Earth outlines generalized |
| Interactive Streamlit connected to SQL | dashboard/app.py | Passed | [Browser run](../tests/browser_check.py) and [controls](../tests/controls.py) | Local Chrome, two widths |
| Country and indicator dashboards | country, compare, indicator, region | Passed | Selected countries, changed series and filters, checked empty results | Five-economy comparison limit |
| Structure and modular Python | src/, dashboard/ | Implemented and reviewed | [Module guide](PROJECT_DOCUMENTATION.md), formatter and tests | Readability is a qualitative judgment |
| Decision support, insights and EDA report | docs/EDA_REPORT.md | Passed | [Findings](EDA_REPORT.md), notebook and Q29 | No credit ratings |
| Final academic documentation | docs/PROJECT_DOCUMENTATION.md | Delivered | [Report](PROJECT_DOCUMENTATION.md), dictionary and evaluation guide | Academic grading remains external |
| Submit within ten days of assignment | Course administration | Unverified | No assignment timestamp or submission record supplied | No course form submitted |

## SQL checks

| Question | File | Status | Independent validation and output | Limit |
|---|---|---|---|---|
| Q01 Retrieve all distinct country names from the dataset. | [Basic](../sql/basic_queries.sql) | Passed | Distinct names in individual rows · [Rows](../data/reports/results/Q01.csv) | See scope in workbook |
| Q02 Count the total number of countries available. | [Basic](../sql/basic_queries.sql) | Passed | Count unique economy codes · [Rows](../data/reports/results/Q02.csv) | See scope in workbook |
| Q03 Find the total number of indicators present. | [Basic](../sql/basic_queries.sql) | Passed | Count trimmed series keys · [Rows](../data/reports/results/Q03.csv) | See scope in workbook |
| Q04 Display the first 10 records of the dataset. | [Basic](../sql/basic_queries.sql) | Passed | Sort a melted subset by the four key columns · [Rows](../data/reports/results/Q04.csv) | See scope in workbook |
| Q05 Calculate the total global debt. | [Basic](../sql/basic_queries.sql) | Passed | Check the source total of USD 8,939,920,662,152 · [Rows](../data/reports/results/Q05.csv) | See scope in workbook |
| Q06 List all unique indicator names. | [Basic](../sql/basic_queries.sql) | Passed | Deduplicate main-file series labels · [Rows](../data/reports/results/Q06.csv) | See scope in workbook |
| Q07 Find the number of records for each country. | [Basic](../sql/basic_queries.sql) | Passed | Count nonblank year cells per economy · [Rows](../data/reports/results/Q07.csv) | See scope in workbook |
| Q08 Display all records where debt is greater than 1 billion USD. | [Basic](../sql/basic_queries.sql) | Passed | Filter annual balances above USD 1bn · [Rows](../data/reports/results/Q08.csv) | See scope in workbook |
| Q09 Find the minimum, maximum, and average debt values. | [Basic](../sql/basic_queries.sql) | Passed | Compare the minimum, maximum and arithmetic mean · [Rows](../data/reports/results/Q09.csv) | See scope in workbook |
| Q10 Count total number of records in the dataset. | [Basic](../sql/basic_queries.sql) | Passed | Count all nonblank year cells · [Rows](../data/reports/results/Q10.csv) | See scope in workbook |
| Q11 Find the total debt for each country. | [Intermediate](../sql/intermediate_queries.sql) | Passed | Match each source balance by code · [Rows](../data/reports/results/Q11.csv) | See scope in workbook |
| Q12 Display the top 10 countries with the highest total debt. | [Intermediate](../sql/intermediate_queries.sql) | Passed | Take ten rows of the sorted 2024 column · [Rows](../data/reports/results/Q12.csv) | See scope in workbook |
| Q13 Find the average debt per country. | [Intermediate](../sql/intermediate_queries.sql) | Passed | Divide each history sum by its own available year count · [Rows](../data/reports/results/Q13.csv) | See scope in workbook |
| Q14 Calculate total debt for each indicator. | [Intermediate](../sql/intermediate_queries.sql) | Passed | Group selected component cells by code and count reporters · [Rows](../data/reports/results/Q14.csv) | Selected components only |
| Q15 Identify the indicator contributing the highest total debt. | [Intermediate](../sql/intermediate_queries.sql) | Passed | Select the largest of the eight component totals · [Rows](../data/reports/results/Q15.csv) | Selected components only |
| Q16 Find the country with the lowest total debt. | [Intermediate](../sql/intermediate_queries.sql) | Passed | Check the smallest reporting balance, Tonga · [Rows](../data/reports/results/Q16.csv) | See scope in workbook |
| Q17 Calculate total debt for each country and indicator combination. | [Intermediate](../sql/intermediate_queries.sql) | Passed | Compare each observed component cell · [Rows](../data/reports/results/Q17.csv) | Selected components only |
| Q18 Count how many indicators each country has. | [Intermediate](../sql/intermediate_queries.sql) | Passed | Count codes with at least one observation · [Rows](../data/reports/results/Q18.csv) | See scope in workbook |
| Q19 Display countries whose total debt is above the global average. | [Intermediate](../sql/intermediate_queries.sql) | Passed | Apply the unweighted annual mean · [Rows](../data/reports/results/Q19.csv) | See scope in workbook |
| Q20 Rank countries based on total debt (highest to lowest). | [Intermediate](../sql/intermediate_queries.sql) | Passed | Check dense ranks against the sorted balances · [Rows](../data/reports/results/Q20.csv) | See scope in workbook |
| Q21 Find the top 5 indicators contributing most to global debt. | [Advanced](../sql/advanced_queries.sql) | Passed | Compare five largest component totals · [Rows](../data/reports/results/Q21.csv) | Selected components only |
| Q22 Calculate percentage contribution of each country to total global debt. | [Advanced](../sql/advanced_queries.sql) | Passed | Recalculate each percentage from the sample balance · [Rows](../data/reports/results/Q22.csv) | See scope in workbook |
| Q23 Identify the top 3 countries for each indicator based on debt. | [Advanced](../sql/advanced_queries.sql) | Passed | Sort within each component and take three · [Rows](../data/reports/results/Q23.csv) | Selected components only |
| Q24 Find the difference between maximum and minimum debt for each country. | [Advanced](../sql/advanced_queries.sql) | Passed | Compare each row’s historical extremes · [Rows](../data/reports/results/Q24.csv) | See scope in workbook |
| Q25 Create a view for the top 10 countries with highest debt. | [Advanced](../sql/advanced_queries.sql) | Passed | Match the ordered top-ten membership from Q12 · [Rows](../data/reports/results/Q25.csv) | View created during setup |
| Q26 Categorize countries into: High Debt Medium Debt Low Debt (based on thresholds) | [Advanced](../sql/advanced_queries.sql) | Passed | Check the bands independently, with 18 high, 51 medium and 51 low · [Rows](../data/reports/results/Q26.csv) | Illustrative cutoffs |
| Q27 Use window functions to calculate cumulative debt per country. | [Advanced](../sql/advanced_queries.sql) | Passed | Accumulate sorted balances once and check the final value against Q5 · [Rows](../data/reports/results/Q27.csv) | Single-year cross-section |
| Q28 Find indicators where average debt is higher than overall average debt. | [Advanced](../sql/advanced_queries.sql) | Passed | Compare each component mean to the mean of 794 observed cells · [Rows](../data/reports/results/Q28.csv) | Selected components only |
| Q29 Identify countries contributing more than 5% of global debt. | [Advanced](../sql/advanced_queries.sql) | Passed | Apply the strict five-percent filter to unrounded shares · [Rows](../data/reports/results/Q29.csv) | See scope in workbook |
| Q30 Find the most dominant indicator (highest contribution) for each country. | [Advanced](../sql/advanced_queries.sql) | Passed | Sort positive balances within each economy and keep the first · [Rows](../data/reports/results/Q30.csv) | Selected components only |
