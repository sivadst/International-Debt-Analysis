# Data dictionary

## Source snapshot

[Original archive](../data/ids.zip) contains the five unmodified files. [Inventory and SHA-256 digests](../data/reports/audit.json) identify this release. The reader successfully decodes each using Windows-1252 after attempting UTF-8 with BOM support. Generated text files use UTF-8.

| CSV | Rows | Role |
|---|---:|---|
| IDS_ALLCountries_Data.csv | 62,983 | Six name and code fields plus 33 year columns |
| IDS_CountryMetaData.csv | 134 | Country code, names, region, income group and local currency |
| IDS_SeriesMetaData.csv | 574 | Code, indicator label, definitions, topic, source and aggregation method |
| IDS_FootNoteMetaData.csv | 2,673 | Explanations tied to an entity, series and year |
| Country-Series - Metadata.csv | 375 | Notes that apply to a country and indicator together |

## MySQL tables and processed files

Each small table has a CSV in `data/processed`. In `debt_data.zip` each member is a long-form CSV named for the indicator. Every value has the same currency or physical unit as its source series. Read identifiers as text and treat year as an integer.

| Table | Primary key | Other fields and meaning |
|---|---|---|
| countries | country_code | country_name is the main-file label. long_name and currency_unit are descriptive. region and income_group come from the codebook. is_aggregate is 1 for the 14 groups. |
| counterpart_area | counterpart_area_code | counterpart_area_name is World for WLD. It identifies the counterpart, distinct from the borrower. |
| indicators | indicator_code | indicator_name preserves the source label. definition prefers the long definition. topic and aggregation_method come from metadata. unit, financial_category and aggregation_policy are computed. metadata_status distinguishes matched, missing and metadata-only codes. |
| debt_data | country_code, counterpart_area_code, indicator_code, year | value is a non-null DECIMAL(34,16). The scale allows exact storage and does not imply 16 reliable fractional digits. |
| country_series_notes | country_code, indicator_code | description holds the supplied note. |
| footnotes | country_code, indicator_code, year | description holds the annual note. Year can predate 2000. |

The three fact codes reference their dimensions. Both note tables reference countries and indicators independently. A note can describe an unobserved cell. An additional index begins with indicator, area and year for cross-sectional reads. The main key supports country histories. [SQL](../sql/schema.sql) specifies every key and type.

## Reports

- [Annual coverage](../data/reports/coverage.csv) separates observed and missing cells, stock reporters and period classification.
- [Rejected lines](../data/reports/rejected.csv) stores the rows without usable identifiers.
- [Indicator gaps](../data/reports/series_gaps.csv), [annual notes without an observed cell](../data/reports/unmatched_footnotes.csv) and [pair notes without a wide record](../data/reports/unmatched_notes.csv) preserve exceptions for review.
- [Query verification](../data/reports/verification.csv) identifies the execution engine, parameter year and row counts. The results directory contains one file per question.
