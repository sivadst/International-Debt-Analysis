-- Q11 Find the total debt for each country.
-- The source already supplies each economy’s total. Read the annual balance directly.
SELECT country_code,country_name,usd FROM economy_stock WHERE year=%(year)s ORDER BY country_code;

-- Q12 Display the top 10 countries with the highest total debt.
-- Sort reporting economies by balance, breaking ties by code.
SELECT country_code,country_name,usd FROM economy_stock WHERE year=%(year)s ORDER BY usd DESC,country_code LIMIT 10;

-- Q13 Find the average debt per country.
-- Average available year-end balances for each economy through the selected year. Years with no balance receive no weight.
SELECT country_code,AVG(usd) AS mean_usd FROM economy_stock WHERE year<=%(year)s GROUP BY country_code ORDER BY country_code;

-- Q14 Calculate total debt for each indicator.
-- Compare the eight selected current-dollar stock components. Each row sums one series across its reporters.
SELECT indicator_code,COUNT(*) AS reporters,SUM(usd) AS usd
FROM component_stock WHERE year=%(year)s GROUP BY indicator_code
ORDER BY usd DESC,indicator_code;

-- Q15 Identify the indicator contributing the highest total debt.
-- Take the largest reported component total from the same set. Coverage may differ.
SELECT indicator_code,COUNT(*) AS reporters,SUM(usd) AS usd
FROM component_stock WHERE year=%(year)s GROUP BY indicator_code
ORDER BY usd DESC,indicator_code LIMIT 1;

-- Q16 Find the country with the lowest total debt.
-- Sort annual stock smallest first. Keep a genuine zero.
SELECT country_code,country_name,usd FROM economy_stock WHERE year=%(year)s ORDER BY usd,country_code LIMIT 1;

-- Q17 Calculate total debt for each country and indicator combination.
-- Read one balance per observed economy and selected stock component. The composite key makes another sum unnecessary.
SELECT country_code,indicator_code,usd FROM component_stock WHERE year=%(year)s ORDER BY country_code,indicator_code;

-- Q18 Count how many indicators each country has.
-- Count distinct observed series across the full file per individual economy.
SELECT country_code,COUNT(DISTINCT indicator_code) AS indicators FROM debt_data JOIN countries USING(country_code)
WHERE is_aggregate=0 GROUP BY country_code ORDER BY country_code;

-- Q19 Display countries whose total debt is above the global average.
-- Compare each balance to the unweighted mean of the same reporters in that year.
SELECT country_code,country_name,usd FROM economy_stock WHERE year=%(year)s
AND usd>(SELECT AVG(usd) FROM economy_stock WHERE year=%(year)s) ORDER BY usd DESC,country_code;

-- Q20 Rank countries based on total debt (highest to lowest).
-- DENSE_RANK assigns equal ranks to equal balances without gaps.
SELECT country_code,country_name,usd,DENSE_RANK() OVER(ORDER BY usd DESC) AS debt_rank
FROM economy_stock WHERE year=%(year)s ORDER BY usd DESC,country_code;
