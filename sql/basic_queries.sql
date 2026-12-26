-- Q01 Retrieve all distinct country names from the dataset.
-- Select each individual economy once. The source also lists groups.
SELECT DISTINCT country_name FROM countries WHERE is_aggregate=0 ORDER BY country_name;

-- Q02 Count the total number of countries available.
-- Count individual entries in the country directory, regardless of year.
SELECT COUNT(*) AS economies FROM countries WHERE is_aggregate=0;

-- Q03 Find the total number of indicators present.
-- Count main-file codes, including those missing definitions. Exclude the metadata-only code.
SELECT COUNT(*) AS indicators FROM indicators WHERE metadata_status<>'Metadata only';

-- Q04 Display the first 10 records of the dataset.
-- Show observed annual rows in reproducible primary-key order. These are mixed series and must stay separate.
SELECT * FROM debt_data ORDER BY country_code,counterpart_area_code,indicator_code,year LIMIT 10;

-- Q05 Calculate the total global debt.
-- Sum the selected year’s reported external stock once per economy. The sample does not cover the entire world.
SELECT COUNT(*) AS reporters,SUM(usd) AS usd FROM economy_stock WHERE year=%(year)s;

-- Q06 List all unique indicator names.
-- List distinct source labels for the main series. Use codes to join.
SELECT DISTINCT indicator_name FROM indicators WHERE metadata_status<>'Metadata only' ORDER BY indicator_name;

-- Q07 Find the number of records for each country.
-- Count all observed annual cells per individual economy, including forward periods. This measures coverage.
SELECT country_code,COUNT(*) AS observations FROM debt_data JOIN countries USING(country_code)
WHERE is_aggregate=0 GROUP BY country_code ORDER BY country_code;

-- Q08 Display all records where debt is greater than 1 billion USD.
-- Filter total external stock above the strict dollar threshold for the selected year.
SELECT country_code,country_name,usd FROM economy_stock WHERE year=%(year)s AND usd>1000000000 ORDER BY usd DESC,country_code;

-- Q09 Find the minimum, maximum, and average debt values.
-- Compare reporting economies within one year. Each has equal weight in the mean.
SELECT MIN(usd) AS minimum_usd,MAX(usd) AS maximum_usd,AVG(usd) AS mean_usd
FROM economy_stock WHERE year=%(year)s;

-- Q10 Count total number of records in the dataset.
-- Count observed annual cells across all entities, series and years. Blank cells have no fact row.
SELECT COUNT(*) AS observations FROM debt_data;
