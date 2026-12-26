CREATE TABLE IF NOT EXISTS countries (
 country_code CHAR(3) PRIMARY KEY,
 country_name VARCHAR(180) NOT NULL, region VARCHAR(150) NOT NULL,
 income_group VARCHAR(80) NOT NULL, currency_unit VARCHAR(180),
 long_name VARCHAR(240), is_aggregate BOOLEAN NOT NULL,
 CHECK (is_aggregate IN (0,1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS counterpart_area (
 counterpart_area_code CHAR(3) PRIMARY KEY, counterpart_area_name VARCHAR(180) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS indicators (
 indicator_code VARCHAR(32) PRIMARY KEY, indicator_name VARCHAR(512) NOT NULL,
 definition TEXT, topic VARCHAR(512), unit VARCHAR(50) NOT NULL,
 financial_category VARCHAR(64) NOT NULL, aggregation_policy VARCHAR(150) NOT NULL,
 metadata_status VARCHAR(40) NOT NULL, aggregation_method VARCHAR(80)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS debt_data (
 country_code CHAR(3) NOT NULL, counterpart_area_code CHAR(3) NOT NULL,
 indicator_code VARCHAR(32) NOT NULL, year SMALLINT UNSIGNED NOT NULL,
 value DECIMAL(34,16) NOT NULL,
 PRIMARY KEY(country_code,counterpart_area_code,indicator_code,year),
 FOREIGN KEY(country_code) REFERENCES countries(country_code),
 FOREIGN KEY(counterpart_area_code) REFERENCES counterpart_area(counterpart_area_code),
 FOREIGN KEY(indicator_code) REFERENCES indicators(indicator_code),
 INDEX ix_indicator_year (indicator_code,counterpart_area_code,year,country_code,value)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS country_series_notes (
 country_code CHAR(3) NOT NULL, indicator_code VARCHAR(32) NOT NULL, description TEXT NOT NULL,
 PRIMARY KEY(country_code,indicator_code),
 FOREIGN KEY(country_code) REFERENCES countries(country_code),
 FOREIGN KEY(indicator_code) REFERENCES indicators(indicator_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS footnotes (
 country_code CHAR(3) NOT NULL, indicator_code VARCHAR(32) NOT NULL,
 year SMALLINT UNSIGNED NOT NULL, description TEXT NOT NULL,
 PRIMARY KEY(country_code,indicator_code,year),
 FOREIGN KEY(country_code) REFERENCES countries(country_code),
 FOREIGN KEY(indicator_code) REFERENCES indicators(indicator_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
