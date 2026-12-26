# Nine-minute live evaluation

Before sharing the screen, run the README setup and tests. Start Streamlit with the database available. Confirm **MySQL**, **2024** and **120 / 120** in Global overview. Keep the executed notebook, schema, Q05 output and verification CSV ready. Keep the local environment file closed.

| Time | Action | What to explain |
|---|---|---|
| 0:00–0:45 | Open Global overview. | “How much external debt did the reporting economies hold at year-end? I use a single total stock series and exclude overlapping groups.” |
| 0:45–1:45 | Open Data quality and the first notebook cells. | Point out five source CSVs, padded codes, five rejected rows and 733,228 blanks. Show the two-row melt example. Explain why a blank differs from zero. |
| 1:45–2:35 | Open schema.sql and data_insertion.py. | Trace IND and DT.DOD.DECT.CD through the dimensions. Explain the four-part primary key, decimal type, batch inserts and rollback. |
| 2:35–3:35 | Return to Global overview. Toggle Lowest and hover on the map. | Explain the USD 8.94tn sample, China and Tonga. Change to 2000 and show the reduced coverage. Restore 2024. |
| 3:35–4:30 | Open Country analysis and choose India. Expand the definition and notes. | “USD 716bn is a year-end balance. The annual change was 10.49%. The service chart measures payments during a year.” |
| 4:30–5:15 | Compare India, Brazil and Mexico. Download the table. | Show a common currency and year. Explain that the percentage column compares each economy with itself. |
| 5:15–6:00 | Open Indicator analysis. Search DT.DOD.DECT.GN.ZS. | Read the denominator and the coverage. A ratio can be compared directly, but adding the ratios would have no useful interpretation. |
| 6:00–6:40 | In Regional analysis select Sub-Saharan Africa and Unclassified. | Show why Ethiopia remains in the total even though its income group is missing. Clear the filters. |
| 6:40–8:15 | SQL explorer, Q5, Q12, Q25, Q26 and Q27. | Show the parameter binding and the view. Change the size thresholds and explain they are analytical bands. The last running total in Q27 matches Q5. Each step adds a different borrower. |
| 8:15–9:00 | Show verification.csv, Q29 and the notebook conclusion. | “The five largest balances account for 54.22%. The sample is incomplete geographically, and after 2024 the file contains forward or unverified amounts.” |

## Recovery

If the server is unavailable, explicitly switch to **Local dataset**. The SQL explorer then shows the saved default MySQL run. Demonstrate the saved results and explain that live parameter changes require MySQL. If the data changes, rebuild, reload, rerun validation and restart the dashboard before presenting.
