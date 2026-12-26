-- Q21 Find the top 5 indicators contributing most to global debt.
-- Rank component balances separately across available economies. Do not add these rows to the parent balance.
SELECT indicator_code,COUNT(*) AS reporters,SUM(usd) AS usd
FROM component_stock WHERE year=%(year)s GROUP BY indicator_code
ORDER BY usd DESC,indicator_code LIMIT 5;

-- Q22 Calculate percentage contribution of each country to total global debt.
-- Divide each annual balance by the combined balance of the same reporters. Multiply by 100.
WITH shares AS (
 SELECT country_code,country_name,usd,100*usd/NULLIF(SUM(usd) OVER(),0) AS share_pct
 FROM economy_stock WHERE year=%(year)s
)
SELECT * FROM shares ORDER BY usd DESC,country_code;

-- Q23 Identify the top 3 countries for each indicator based on debt.
-- Restart ordering inside each selected component. Use code to resolve tied balances.
WITH ranked AS (
 SELECT indicator_code,country_code,usd,ROW_NUMBER() OVER(PARTITION BY indicator_code ORDER BY usd DESC,country_code) AS place_no
 FROM component_stock WHERE year=%(year)s
)
SELECT * FROM ranked WHERE place_no<=3 ORDER BY indicator_code,place_no;

-- Q24 Find the difference between maximum and minimum debt for each country.
-- Subtract the smallest from the largest reported historical balance up to the selected year. This is a range, not growth.
SELECT country_code,MAX(usd)-MIN(usd) AS range_usd FROM economy_stock
WHERE year<=%(year)s GROUP BY country_code ORDER BY country_code;

-- Q25 Create a view for the top 10 countries with highest debt.
-- Initialization creates top_ten in views.sql. Read one annual partition and compare its membership to Q12.
SELECT country_code,country_name,usd FROM top_ten WHERE year=%(year)s ORDER BY position;

-- Q26 Categorize countries into: High Debt Medium Debt Low Debt (based on thresholds)
-- Apply inclusive dollar cutoffs to annual stock. The bands describe size only and have no credit-risk meaning.
SELECT country_code,usd,CASE WHEN usd>=%(high)s THEN 'High Debt'
 WHEN usd>=%(medium)s THEN 'Medium Debt' ELSE 'Low Debt' END AS band
FROM economy_stock WHERE year=%(year)s ORDER BY usd DESC,country_code;

-- Q27 Use window functions to calculate cumulative debt per country.
-- Walk down the annual leaderboard and add a different economy at each step. The last running balance equals Q5.
SELECT country_code,usd,SUM(usd) OVER(ORDER BY usd DESC,country_code ROWS UNBOUNDED PRECEDING) AS running_usd
FROM economy_stock WHERE year=%(year)s ORDER BY usd DESC,country_code;

-- Q28 Find indicators where average debt is higher than overall average debt.
-- Compare the mean of each component to the pooled mean of all observed economy-component balances for that year.
WITH selected AS (SELECT * FROM component_stock WHERE year=%(year)s)
SELECT indicator_code,AVG(usd) AS mean_usd FROM selected GROUP BY indicator_code
HAVING AVG(usd)>(SELECT AVG(usd) FROM selected) ORDER BY indicator_code;

-- Q29 Identify countries contributing more than 5% of global debt.
-- Filter Q22 to shares strictly above five percent. Calculate shares before applying the filter.
WITH shares AS (
 SELECT country_code,country_name,usd,100*usd/NULLIF(SUM(usd) OVER(),0) AS share_pct
 FROM economy_stock WHERE year=%(year)s
)
SELECT * FROM shares WHERE share_pct>5 ORDER BY usd DESC,country_code;

-- Q30 Find the most dominant indicator (highest contribution) for each country.
-- Pick the largest positive reported component per economy. Resolve ties alphabetically by code. No positive component means no winner.
WITH ranked AS (
 SELECT country_code,indicator_code,usd,ROW_NUMBER() OVER(PARTITION BY country_code ORDER BY usd DESC,indicator_code) AS place_no
 FROM component_stock WHERE year=%(year)s AND usd>0
)
SELECT country_code,indicator_code,usd FROM ranked WHERE place_no=1 ORDER BY country_code;
