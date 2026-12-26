# International Debt Analysis

**Selvasiva S · GUVI capstone · Python, MySQL 8 and Streamlit**

[Open the public dashboard](https://international-debt-analysis.streamlit.app/)

How much external debt did reporting economies owe at year-end, and how concentrated was it? This project turns five supplied World Bank files into a reproducible database, 30 checked SQL answers and a seven-page dashboard.

In 2024, **120 economies reported USD 8.9399 trillion** in total external debt. The five largest balances represented **54.22%**. The calculation uses one year and one indicator, `DT.DOD.DECT.CD`. It excludes the 14 aggregate rows. These are sample figures and do not cover every economy worldwide.

![Global overview with MySQL data, annual trend and rankings](docs/screens/overview.png)

## How it works

| Stage | Files | Purpose |
|---|---|---|
| Source | [data/ids.zip](data/ids.zip) | Five original CSVs, byte-preserved. [Checksums](data/reports/audit.json) |
| Processing | [src/data_cleaning.py](src/data_cleaning.py) | Pandas melts 33 year columns, parses decimals, validates keys and writes long CSVs plus coverage reports |
| Storage | [sql/schema.sql](sql/schema.sql), [loader](src/data_insertion.py) | InnoDB tables link countries, counterpart area and indicators to observations. Two note tables preserve annotations. |
| Analysis | [SQL views](sql/views.sql), [src/analysis.py](src/analysis.py) | SQL or local per-series reads support annual rankings, trends and definitions |
| Verification | [src/validation.py](src/validation.py), [tests](tests/) | Compare MySQL with the original wide CSV and save complete result tables |
| Presentation | [dashboard/app.py](dashboard/app.py), [executed notebook](notebooks/eda.ipynb) | Streamlit, Plotly, Altair and Matplotlib |

### Start locally

Use Python 3.11 and run these PowerShell commands. If already inside the project, start at the virtual environment command.

```powershell
git clone https://github.com/sivadst/International-Debt-Analysis.git
Set-Location International-Debt-Analysis
py -3.11 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements-dev.txt
& $py -m src.data_cleaning
& $py -m streamlit run dashboard/app.py
```

Open [localhost:8501](http://localhost:8501). The public app uses **Local dataset** mode with the bundled IDS files and verified MySQL exports. The dashboard only offers live MySQL when DB_NAME explicitly identifies a dedicated ids_ schema, DB_USER and DB_PASSWORD are present and the port is valid. Older database settings cannot select an unrelated schema. On first launch it can also generate the processed files automatically. The local SQL explorer shows the verified default result exports. Stop Streamlit with Ctrl+C before switching setup. For dashboard-only deployment use `requirements.txt`, Python 3.11 and the existing entry point `dashboard/app.py`.

### Run the live MySQL evaluation

Use a running MySQL 8 server and a dedicated database named `ids_capstone` or another name beginning `ids_`. Create a local loader account in MySQL with permission to create and manage that schema, including tables and views. Keep access scoped to that database. The loader creates the schema if absent and **replaces the contents of its six project tables** in a transaction. It does not drop databases. Use an empty dedicated schema for the first run.

```powershell
Copy-Item .env.example .env
```

Set DB_HOST, DB_PORT, DB_NAME, DB_USER and DB_PASSWORD in your private .env. Existing environment variables take precedence. Never commit that file. For a hosted dashboard use a read-only database user with SELECT on the database, or run local dataset mode.

```powershell
& $py -m src.data_insertion
& $py -m src.validation
& $py notebooks/execute.py
& $py -m streamlit run dashboard/app.py
```

Choose **MySQL** in the sidebar. Change the reporting year, compare up to five borrowers or select one of the 30 queries. SQL parameters use MySQL Connector/Python syntax. The [workbook](docs/SQL_EXPLANATION.md) includes each question, its interpretation, code, parameters and actual result. SQL execution is limited to the predefined statements.

### Run tests

```powershell
& $py -m pytest -q tests/test_pipeline.py
# Enable these only on the dedicated test schema. The second flag reloads all project data.
$env:IDS_TEST_MYSQL = "1"
$env:IDS_TEST_RELOAD = "1"
& $py -m pytest -q
```

For the optional browser checks, start a separate localhost-only test server. Keep the agent API off in normal use.

```powershell
& $py -m streamlit run dashboard/app.py --server.headless=true --server.address=127.0.0.1 --server.port=8765 --server.enableAgentApi=true
```

In a second PowerShell terminal at the project root, use the following commands with Chrome installed and the live database ready. The browser script refreshes screenshots.

```powershell
.\.venv\Scripts\python.exe -m tests.controls
.\.venv\Scripts\python.exe tests/browser_check.py
```

## Dashboard and results

![India’s stock and annual change in the live dashboard](docs/screens/country.png)

[Comparison](docs/screens/compare.png) · [Indicator](docs/screens/indicator.png) · [Regions](docs/screens/region.png) · [SQL explorer](docs/screens/sql.png) · [Data quality](docs/screens/quality.png) · [Mobile](docs/screens/mobile.png)

The source has 62,983 rows, 62,978 valid keys and 576 main series. Of 2,078,274 possible cells, 733,228 were blank. The 1,345,046 observed values include genuine zeros and signed flows. Historical stock is available from 2000 through 2024. Later entries through 2032 belong to selected payment and disbursement families and remain outside historical stock analysis. Source rounding and varying coverage limit precision. Nominal balances alone cannot establish debt sustainability.

**2024 leaders** were China at USD 2.42 trillion, India at USD 716 billion, Brazil at USD 605 billion, Mexico at USD 591 billion and Turkiye at USD 515 billion. [Full rankings](data/reports/results/Q20.csv) · [EDA and limitations](docs/EDA_REPORT.md)

## Documentation

- [Project report and module guide](docs/PROJECT_DOCUMENTATION.md) · [Data dictionary](docs/DATA_DICTIONARY.md) · [Methodology](docs/METHODOLOGY.md)
- [Coverage matrix](docs/COVERAGE.md) · [Validation record](docs/VALIDATION.md) · [Live demo](docs/EVALUATION_GUIDE.md) · [55 viva questions](docs/VIVA_QUESTIONS.md)

## Data attribution

World Bank, [International Debt Statistics](https://datacatalog.worldbank.org/search/dataset/0038015/international-debt-statistics), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original CSV bytes are preserved. Transformations, classifications and calculations are described above. No World Bank endorsement is implied. The local map uses [Natural Earth](https://www.naturalearthdata.com/) public-domain country boundaries at 1:110m and selected 1:50m outlines for smaller economies. They are illustrative.

The rebuild removes previously tracked environment files from the current tree. Treat any real credentials previously committed as exposed and rotate them. Historical commits remain unchanged.
