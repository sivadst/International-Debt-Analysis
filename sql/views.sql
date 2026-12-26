CREATE OR REPLACE VIEW economy_stock AS
 SELECT d.year,c.country_code,c.country_name,d.value AS usd
 FROM debt_data d JOIN countries c USING(country_code)
 WHERE d.indicator_code='DT.DOD.DECT.CD' AND d.counterpart_area_code='WLD'
 AND c.is_aggregate=0;

CREATE OR REPLACE VIEW component_stock AS
 SELECT d.year,c.country_code,c.country_name,d.indicator_code,d.value AS usd
 FROM debt_data d JOIN countries c USING(country_code)
 JOIN indicators i USING(indicator_code)
 WHERE c.is_aggregate=0 AND d.counterpart_area_code='WLD'
 AND i.unit='Current USD' AND i.financial_category='Debt stock'
 AND d.indicator_code IN ('DT.DOD.BLAT.CD','DT.DOD.MLAT.CD','DT.DOD.PBND.CD',
 'DT.DOD.PCBK.CD','DT.DOD.PROP.CD','DT.DOD.DPNG.CD','DT.DOD.DSTC.CD','DT.DOD.DIMF.CD');

CREATE OR REPLACE VIEW top_ten AS
 SELECT * FROM (
  SELECT s.*,ROW_NUMBER() OVER(PARTITION BY year ORDER BY usd DESC,country_code) AS position
  FROM economy_stock s
 ) ranked WHERE position<=10;
