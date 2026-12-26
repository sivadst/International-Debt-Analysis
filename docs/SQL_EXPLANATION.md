# SQL workbook

The three sections of the GUVI brief each start at 1. This workbook numbers them continuously and keeps the original wording, joining the line breaks in Q26. Run `python -m src.validation` to execute these Connector/Python statements with bound values. [View definitions](../sql/views.sql) and [table definitions](../sql/schema.sql) run first during initialization. Do not paste the Python parameter markers into Workbench.

Unless marked otherwise, stock rows represent one economy, WLD and one year in current USD. Counts and the first ten records have wider scope. Component questions use the eight series in [the methodology](METHODOLOGY.md). All result links below point to complete MySQL 8.4.11 exports. [Verification log](../data/reports/verification.csv) records the row counts. The independent check compares every returned field after sorting rows, using an absolute tolerance below 10⁻¹² for decimal arithmetic. Ranks and running values are checked explicitly.

## Basic queries

### Q01. Retrieve all distinct country names from the dataset.

Select each individual economy once. The source also lists groups.

No parameters.

```sql
SELECT DISTINCT country_name FROM countries WHERE is_aggregate=0 ORDER BY country_name;
```

[MySQL output · 120 rows](../data/reports/results/Q01.csv) · **Passed.** Distinct names in individual rows.

### Q02. Count the total number of countries available.

Count individual entries in the country directory, regardless of year.

No parameters.

```sql
SELECT COUNT(*) AS economies FROM countries WHERE is_aggregate=0;
```

[MySQL output · 1 row](../data/reports/results/Q02.csv) · **Passed.** Count unique economy codes.

### Q03. Find the total number of indicators present.

Count main-file codes, including those missing definitions. Exclude the metadata-only code.

No parameters.

```sql
SELECT COUNT(*) AS indicators FROM indicators WHERE metadata_status<>'Metadata only';
```

[MySQL output · 1 row](../data/reports/results/Q03.csv) · **Passed.** Count trimmed series keys.

### Q04. Display the first 10 records of the dataset.

Show observed annual rows in reproducible primary-key order. These are mixed series and must stay separate.

No parameters.

```sql
SELECT * FROM debt_data ORDER BY country_code,counterpart_area_code,indicator_code,year LIMIT 10;
```

[MySQL output · 10 rows](../data/reports/results/Q04.csv) · **Passed.** Sort a melted subset by the four key columns.

### Q05. Calculate the total global debt.

Sum the selected year’s reported external stock once per economy. The sample does not cover the entire world.

The verified run binds year = 2024.

```sql
SELECT COUNT(*) AS reporters,SUM(usd) AS usd FROM economy_stock WHERE year=%(year)s;
```

[MySQL output · 1 row](../data/reports/results/Q05.csv) · **Passed.** Check the source total of USD 8,939,920,662,152.

### Q06. List all unique indicator names.

List distinct source labels for the main series. Use codes to join.

No parameters.

```sql
SELECT DISTINCT indicator_name FROM indicators WHERE metadata_status<>'Metadata only' ORDER BY indicator_name;
```

[MySQL output · 576 rows](../data/reports/results/Q06.csv) · **Passed.** Deduplicate main-file series labels.

### Q07. Find the number of records for each country.

Count all observed annual cells per individual economy, including forward periods. This measures coverage.

No parameters.

```sql
SELECT country_code,COUNT(*) AS observations FROM debt_data JOIN countries USING(country_code)
WHERE is_aggregate=0 GROUP BY country_code ORDER BY country_code;
```

[MySQL output · 120 rows](../data/reports/results/Q07.csv) · **Passed.** Count nonblank year cells per economy.

### Q08. Display all records where debt is greater than 1 billion USD.

Filter total external stock above the strict dollar threshold for the selected year.

The verified run binds year = 2024.

```sql
SELECT country_code,country_name,usd FROM economy_stock WHERE year=%(year)s AND usd>1000000000 ORDER BY usd DESC,country_code;
```

[MySQL output · 108 rows](../data/reports/results/Q08.csv) · **Passed.** Filter annual balances above USD 1bn.

### Q09. Find the minimum, maximum, and average debt values.

Compare reporting economies within one year. Each has equal weight in the mean.

The verified run binds year = 2024.

```sql
SELECT MIN(usd) AS minimum_usd,MAX(usd) AS maximum_usd,AVG(usd) AS mean_usd
FROM economy_stock WHERE year=%(year)s;
```

[MySQL output · 1 row](../data/reports/results/Q09.csv) · **Passed.** Compare the minimum, maximum and arithmetic mean.

### Q10. Count total number of records in the dataset.

Count observed annual cells across all entities, series and years. Blank cells have no fact row.

No parameters.

```sql
SELECT COUNT(*) AS observations FROM debt_data;
```

[MySQL output · 1 row](../data/reports/results/Q10.csv) · **Passed.** Count all nonblank year cells.

## Intermediate queries

### Q11. Find the total debt for each country.

The source already supplies each economy’s total. Read the annual balance directly.

The verified run binds year = 2024.

```sql
SELECT country_code,country_name,usd FROM economy_stock WHERE year=%(year)s ORDER BY country_code;
```

[MySQL output · 120 rows](../data/reports/results/Q11.csv) · **Passed.** Match each source balance by code.

### Q12. Display the top 10 countries with the highest total debt.

Sort reporting economies by balance, breaking ties by code.

The verified run binds year = 2024.

```sql
SELECT country_code,country_name,usd FROM economy_stock WHERE year=%(year)s ORDER BY usd DESC,country_code LIMIT 10;
```

[MySQL output · 10 rows](../data/reports/results/Q12.csv) · **Passed.** Take ten rows of the sorted 2024 column.

### Q13. Find the average debt per country.

Average available year-end balances for each economy through the selected year. Years with no balance receive no weight.

The verified run binds year = 2024.

```sql
SELECT country_code,AVG(usd) AS mean_usd FROM economy_stock WHERE year<=%(year)s GROUP BY country_code ORDER BY country_code;
```

[MySQL output · 120 rows](../data/reports/results/Q13.csv) · **Passed.** Divide each history sum by its own available year count.

### Q14. Calculate total debt for each indicator.

Compare the eight selected current-dollar stock components. Each row sums one series across its reporters.

The verified run binds year = 2024.

```sql
SELECT indicator_code,COUNT(*) AS reporters,SUM(usd) AS usd
FROM component_stock WHERE year=%(year)s GROUP BY indicator_code
ORDER BY usd DESC,indicator_code;
```

[MySQL output · 8 rows](../data/reports/results/Q14.csv) · **Passed.** Group selected component cells by code and count reporters.

### Q15. Identify the indicator contributing the highest total debt.

Take the largest reported component total from the same set. Coverage may differ.

The verified run binds year = 2024.

```sql
SELECT indicator_code,COUNT(*) AS reporters,SUM(usd) AS usd
FROM component_stock WHERE year=%(year)s GROUP BY indicator_code
ORDER BY usd DESC,indicator_code LIMIT 1;
```

[MySQL output · 1 row](../data/reports/results/Q15.csv) · **Passed.** Select the largest of the eight component totals.

### Q16. Find the country with the lowest total debt.

Sort annual stock smallest first. Keep a genuine zero.

The verified run binds year = 2024.

```sql
SELECT country_code,country_name,usd FROM economy_stock WHERE year=%(year)s ORDER BY usd,country_code LIMIT 1;
```

[MySQL output · 1 row](../data/reports/results/Q16.csv) · **Passed.** Check the smallest reporting balance, Tonga.

### Q17. Calculate total debt for each country and indicator combination.

Read one balance per observed economy and selected stock component. The composite key makes another sum unnecessary.

The verified run binds year = 2024.

```sql
SELECT country_code,indicator_code,usd FROM component_stock WHERE year=%(year)s ORDER BY country_code,indicator_code;
```

[MySQL output · 794 rows](../data/reports/results/Q17.csv) · **Passed.** Compare each observed component cell.

### Q18. Count how many indicators each country has.

Count distinct observed series across the full file per individual economy.

No parameters.

```sql
SELECT country_code,COUNT(DISTINCT indicator_code) AS indicators FROM debt_data JOIN countries USING(country_code)
WHERE is_aggregate=0 GROUP BY country_code ORDER BY country_code;
```

[MySQL output · 120 rows](../data/reports/results/Q18.csv) · **Passed.** Count codes with at least one observation.

### Q19. Display countries whose total debt is above the global average.

Compare each balance to the unweighted mean of the same reporters in that year.

The verified run binds year = 2024.

```sql
SELECT country_code,country_name,usd FROM economy_stock WHERE year=%(year)s
AND usd>(SELECT AVG(usd) FROM economy_stock WHERE year=%(year)s) ORDER BY usd DESC,country_code;
```

[MySQL output · 19 rows](../data/reports/results/Q19.csv) · **Passed.** Apply the unweighted annual mean.

### Q20. Rank countries based on total debt (highest to lowest).

DENSE_RANK assigns equal ranks to equal balances without gaps.

The verified run binds year = 2024.

```sql
SELECT country_code,country_name,usd,DENSE_RANK() OVER(ORDER BY usd DESC) AS debt_rank
FROM economy_stock WHERE year=%(year)s ORDER BY usd DESC,country_code;
```

[MySQL output · 120 rows](../data/reports/results/Q20.csv) · **Passed.** Check dense ranks against the sorted balances.

## Advanced queries

### Q21. Find the top 5 indicators contributing most to global debt.

Rank component balances separately across available economies. Do not add these rows to the parent balance.

The verified run binds year = 2024.

```sql
SELECT indicator_code,COUNT(*) AS reporters,SUM(usd) AS usd
FROM component_stock WHERE year=%(year)s GROUP BY indicator_code
ORDER BY usd DESC,indicator_code LIMIT 5;
```

[MySQL output · 5 rows](../data/reports/results/Q21.csv) · **Passed.** Compare five largest component totals.

### Q22. Calculate percentage contribution of each country to total global debt.

Divide each annual balance by the combined balance of the same reporters. Multiply by 100.

The verified run binds year = 2024.

```sql
WITH shares AS (
 SELECT country_code,country_name,usd,100*usd/NULLIF(SUM(usd) OVER(),0) AS share_pct
 FROM economy_stock WHERE year=%(year)s
)
SELECT * FROM shares ORDER BY usd DESC,country_code;
```

[MySQL output · 120 rows](../data/reports/results/Q22.csv) · **Passed.** Recalculate each percentage from the sample balance.

### Q23. Identify the top 3 countries for each indicator based on debt.

Restart ordering inside each selected component. Use code to resolve tied balances.

The verified run binds year = 2024.

```sql
WITH ranked AS (
 SELECT indicator_code,country_code,usd,ROW_NUMBER() OVER(PARTITION BY indicator_code ORDER BY usd DESC,country_code) AS place_no
 FROM component_stock WHERE year=%(year)s
)
SELECT * FROM ranked WHERE place_no<=3 ORDER BY indicator_code,place_no;
```

[MySQL output · 24 rows](../data/reports/results/Q23.csv) · **Passed.** Sort within each component and take three.

### Q24. Find the difference between maximum and minimum debt for each country.

Subtract the smallest from the largest reported historical balance up to the selected year. This is a range, not growth.

The verified run binds year = 2024.

```sql
SELECT country_code,MAX(usd)-MIN(usd) AS range_usd FROM economy_stock
WHERE year<=%(year)s GROUP BY country_code ORDER BY country_code;
```

[MySQL output · 120 rows](../data/reports/results/Q24.csv) · **Passed.** Compare each row’s historical extremes.

### Q25. Create a view for the top 10 countries with highest debt.

Initialization creates top_ten in views.sql. Read one annual partition and compare its membership to Q12.

The verified run binds year = 2024.

```sql
CREATE OR REPLACE VIEW top_ten AS
 SELECT * FROM (
  SELECT s.*,ROW_NUMBER() OVER(PARTITION BY year ORDER BY usd DESC,country_code) AS position
  FROM economy_stock s
 ) ranked WHERE position<=10;
```

```sql
SELECT country_code,country_name,usd FROM top_ten WHERE year=%(year)s ORDER BY position;
```

[MySQL output · 10 rows](../data/reports/results/Q25.csv) · **Passed.** Match the ordered top-ten membership from Q12.

### Q26. Categorize countries into: High Debt Medium Debt Low Debt (based on thresholds)

Apply inclusive dollar cutoffs to annual stock. The bands describe size only and have no credit-risk meaning.

The verified run binds year = 2024. Medium starts at USD 10 billion and high starts at USD 100 billion. The bindings are 10000000000 and 100000000000.

```sql
SELECT country_code,usd,CASE WHEN usd>=%(high)s THEN 'High Debt'
 WHEN usd>=%(medium)s THEN 'Medium Debt' ELSE 'Low Debt' END AS band
FROM economy_stock WHERE year=%(year)s ORDER BY usd DESC,country_code;
```

[MySQL output · 120 rows](../data/reports/results/Q26.csv) · **Passed.** Check the bands independently, with 18 high, 51 medium and 51 low.

### Q27. Use window functions to calculate cumulative debt per country.

Walk down the annual leaderboard and add a different economy at each step. The last running balance equals Q5.

The verified run binds year = 2024.

```sql
SELECT country_code,usd,SUM(usd) OVER(ORDER BY usd DESC,country_code ROWS UNBOUNDED PRECEDING) AS running_usd
FROM economy_stock WHERE year=%(year)s ORDER BY usd DESC,country_code;
```

[MySQL output · 120 rows](../data/reports/results/Q27.csv) · **Passed.** Accumulate sorted balances once and check the final value against Q5.

### Q28. Find indicators where average debt is higher than overall average debt.

Compare the mean of each component to the pooled mean of all observed economy-component balances for that year.

The verified run binds year = 2024.

```sql
WITH selected AS (SELECT * FROM component_stock WHERE year=%(year)s)
SELECT indicator_code,AVG(usd) AS mean_usd FROM selected GROUP BY indicator_code
HAVING AVG(usd)>(SELECT AVG(usd) FROM selected) ORDER BY indicator_code;
```

[MySQL output · 3 rows](../data/reports/results/Q28.csv) · **Passed.** Compare each component mean to the mean of 794 observed cells.

### Q29. Identify countries contributing more than 5% of global debt.

Filter Q22 to shares strictly above five percent. Calculate shares before applying the filter.

The verified run binds year = 2024.

```sql
WITH shares AS (
 SELECT country_code,country_name,usd,100*usd/NULLIF(SUM(usd) OVER(),0) AS share_pct
 FROM economy_stock WHERE year=%(year)s
)
SELECT * FROM shares WHERE share_pct>5 ORDER BY usd DESC,country_code;
```

[MySQL output · 5 rows](../data/reports/results/Q29.csv) · **Passed.** Apply the strict five-percent filter to unrounded shares.

### Q30. Find the most dominant indicator (highest contribution) for each country.

Pick the largest positive reported component per economy. Resolve ties alphabetically by code. No positive component means no winner.

The verified run binds year = 2024.

```sql
WITH ranked AS (
 SELECT country_code,indicator_code,usd,ROW_NUMBER() OVER(PARTITION BY country_code ORDER BY usd DESC,indicator_code) AS place_no
 FROM component_stock WHERE year=%(year)s AND usd>0
)
SELECT country_code,indicator_code,usd FROM ranked WHERE place_no=1 ORDER BY country_code;
```

[MySQL output · 120 rows](../data/reports/results/Q30.csv) · **Passed.** Sort positive balances within each economy and keep the first.
