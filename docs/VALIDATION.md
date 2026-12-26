# Validation record

Local Windows run with Python 3.11, MySQL Community Server 8.4.11, Streamlit 1.68.0 and headless Chrome at 1440 × 960 and 390 × 844.

| Check | Evidence |
|---|---|
| Ingestion | 134 countries and groups, 1 area, 577 indicator keys, 375 country notes, 2,673 footnotes, 1,345,046 observations |
| Signed amounts | MySQL counted 160,699 zeros and 132,799 negatives across all entities, indicators and periods |
| Integrity | Duplicate key insert returned MySQL 1062. Invalid parent returned 1452. Both probes ran inside transactions and rolled back. |
| Idempotence | Reapplied a full load and checked every table count and Q5 |
| Query parity | [All 30 answers](../data/reports/verification.csv) compared field by field against Pandas on the wide CSV |
| Query plan | EXPLAIN on economy_stock for 2024 scans the 134-entry country directory and uses eq_ref on the full primary key for each qualifying fact |
| Notebook | Executed from the first cell with 7 embedded plots. No error outputs. |
| Pytest | 83 passed with both MySQL flags set, including 45 checks that also run offline |
| Fresh setup | Installed requirements-dev.txt into a new environment, ran pip check, rebuilt from tracked files, passed 45 offline tests and verified the local overview through AppTest |
| Reproducibility | Both local builds produced debt_data.zip SHA-256 fb204ab7b342231ecf138265a60522a62d09eb1bbd40efb9ac1c84ed1a724bab |
| Browser | All seven pages rendered at each width. Eight desktop CSV downloads produced files. No page exceptions or horizontal document overflow in the final navigation run. |
| Interaction | Changed years, ranking order, country, service, peers, indicator, region, income and source. Exercised all 30 question options, invalid bands and empty combinations. |

See [setup and commands](../README.md). Tests ran locally. These results do not certify a hosted deployment, independent accessibility compliance, or load under multiple concurrent users.
