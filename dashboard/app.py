"""Streamlit entry point. All pages share the same economy and reporting scope."""

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from mysql.connector import Error

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dashboard.charts import bars, money, table, trend, world
from src.analysis import (
    annual_changes,
    answer,
    catalog,
    dimension,
    observations,
    ranking,
)
from src.data_cleaning import CLEAN, REPORT, ROOT, STOCK, build
from src.database_connection import mysql_configured

st.set_page_config(layout="wide", page_icon=":material/public:")
read_series = st.cache_data(
    ttl=600, max_entries=32, show_spinner="Loading observations…"
)(observations)
directory = st.cache_data(ttl=600, show_spinner=False)(dimension)


@st.cache_resource
def prepare():
    if not (CLEAN / "debt_data.zip").exists():
        build()
    return True


def header(title, detail):
    st.caption(
        f"INTERNATIONAL DEBT ANALYSIS   /   {year}   /   {'MySQL' if live else 'Local dataset'}"
    )
    st.title(title)
    st.caption(detail)


def metrics(items):
    for col, (label, value) in zip(st.columns(len(items), border=True), items):
        col.metric(label, value)


def details(code, country=None):
    row = indicators.loc[code]
    with st.expander("Definition and notes · " + code):
        st.text(row.indicator_name)
        st.write(row.definition or "The source provides no definition.")
        st.caption(f"{row.unit} · {row.financial_category} · {row.aggregation_policy}")
        if country:
            for name in ["country_series_notes", "footnotes"]:
                notes = directory(name, live)
                match = notes[
                    (notes.country_code == country) & (notes.indicator_code == code)
                ]
                if "year" in notes:
                    match = match[match.year == year]
                for note in match.description:
                    st.write(note)
                if match.empty:
                    st.caption(f"No matching {name.replace('_', ' ')}.")


def overview():
    header(
        "Global overview",
        "External debt owed to nonresidents at year-end  ·  Current US dollars  ·  Individual economies only",
    )
    total = current.value.sum()
    past = ranking(stock, year - 1)
    growth = "—"
    if set(past.country_code) == set(current.country_code) and past.value.sum():
        growth = f"{(total / past.value.sum() - 1):+.2%}"
    metrics(
        [
            ("Combined external stock", money(total)),
            ("Annual change", growth),
            ("Reporting economies", f"{len(current)} / {len(geo)}"),
            ("Stock coverage", f"{len(current) / len(geo):.1%}"),
        ]
    )
    left, right = st.columns([1.2, 1], border=True)
    with left:
        st.subheader("Combined stock over time")
        st.caption("Current USD  ·  Reporting economies can change each year")
        by_year = history.groupby("year").value.agg(["sum", "size"]).reset_index()
        trend(by_year, metric="sum")
    with right:
        st.subheader("Economy rankings")
        side = st.segmented_control(
            "Ranking order",
            ["Highest", "Lowest"],
            default="Highest",
            required=True,
            key="rank_side",
            label_visibility="collapsed",
        )
        bars(
            current.head(8) if side == "Highest" else current.tail(8),
            "country_name",
            height=286,
        )
    with st.container(border=True):
        st.subheader("External stock by reporting economy")
        st.caption(
            "Hover for the reporting economy’s stock. Gray areas have no reported value in this sample. Color uses a square-root scale."
        )
        world(current)
        st.caption("Source · World Bank IDS  /  Boundaries · Natural Earth")
    st.subheader("Combined stock by region")
    bars(current.groupby("region").value.sum().reset_index(), "region")
    details(STOCK)
    table(
        current[
            ["country_name", "country_code", "region", "year", "value", "change_pct"]
        ],
        f"stock_{year}",
    )


def country():
    header(
        "Country analysis", "External debt stock and annual payments  ·  Current USD"
    )
    key = st.selectbox(
        "Economy", codes, index=codes.index("IND"), format_func=names.get, key="country"
    )
    row = geo.loc[key]
    st.subheader(row.long_name)
    st.caption(
        f"{row.region}   /   {row.income_group}   /   {row.currency_unit}   /   {key}"
    )
    data = history[history.country_code == key]
    one = data[data.year == year]
    if one.empty:
        st.info(f"No total stock reported for {year}.")
    else:
        pct = one.change_pct.iloc[0]
        metrics(
            [
                ("External stock", money(one.value.iloc[0])),
                ("Annual change", "—" if pd.isna(pct) else f"{pct:+.2f}%"),
                ("Sample share", f"{one.value.iloc[0] / current.value.sum():.2%}"),
            ]
        )
    details(STOCK, key)
    left, right = st.columns(2, border=True)
    with left:
        st.subheader("External stock")
        trend(data)
    with right:
        st.subheader("Annual change")
        trend(data, metric="change_pct", unit="%")
    services = indicators.index[
        indicators.indicator_code.str.startswith(("DT.TDS.", "DT.INT.", "DT.AMT."))
    ].tolist()
    service = st.selectbox(
        "Debt service, interest or principal",
        services,
        index=services.index("DT.TDS.DECT.CD"),
        format_func=label,
        key="service",
    )
    amounts = read_series(service, live)
    flow = amounts[(amounts.country_code == key) & (amounts.year <= year)]
    trend(flow, unit=indicators.at[service, "unit"])
    details(service, key)
    table(data[["year", "value", "change_pct"]], f"{key}_stock_{year}")


def compare():
    header(
        "Country comparison",
        "Same annual stock measure for up to five economies  ·  Current USD",
    )
    chosen = st.multiselect(
        "Economies",
        codes,
        default=["IND", "BRA", "MEX"],
        format_func=names.get,
        max_selections=5,
        key="peers",
    )
    if not chosen:
        st.info("Choose at least one economy to begin.")
        return
    data = history[history.country_code.isin(chosen)]
    selected = current.set_index("country_code").reindex(chosen)
    selected["country_name"] = [names[c] for c in chosen]
    selected["year"] = year
    st.caption(
        "Missing balances and changes are unavailable. Annual change requires the immediately preceding year."
    )
    st.subheader(f"Balances in {year}")
    bars(selected.dropna(subset=["value"]), "country_name", height=210)
    trend(data, "country_name")
    table(selected[["country_name", "year", "value", "change_pct"]], f"peers_{year}")


def label(code):
    return f"{code}  ·  {indicators.at[code, 'indicator_name']}"


def indicator():
    header(
        "Indicator analysis", "Compare one indicator at a time. Search by code or name."
    )
    options = indicators.index[indicators.metadata_status != "Metadata only"].tolist()
    code = st.selectbox(
        "Indicator",
        options,
        index=options.index(STOCK),
        format_func=label,
        key="indicator",
    )
    info = indicators.loc[code]
    st.subheader(info.indicator_name)
    st.caption(
        f"{code}   /   {info.unit}   /   {info.financial_category}   /   Metadata · {info.metadata_status}"
    )
    st.write(info.definition or "Definition absent from supplied metadata.")
    frame = read_series(code, live)
    snap = ranking(frame, year)
    st.caption(
        f"{len(snap)} of {len(geo)} economies reported this measure in {year}. {info.aggregation_policy}."
    )
    if frame.empty:
        st.info("No economy observations in this series.")
        return
    candidates = sorted(frame.country_code.unique(), key=names.get)
    key = st.selectbox(
        "Trend economy",
        candidates,
        index=candidates.index("IND") if "IND" in candidates else 0,
        format_func=names.get,
        key="focus",
    )
    left, right = st.columns(2, border=True)
    with left:
        st.subheader(names[key])
        trend(frame[(frame.country_code == key) & (frame.year <= year)], unit=info.unit)
    with right:
        st.subheader(f"Highest reported values · {year}")
        bars(snap.head(8), "country_name", unit=info.unit)
    details(code, key)
    table(snap[["country_name", "year", "value"]], f"{code}_{year}")


def region():
    header(
        "Regional analysis",
        "Groups are rebuilt from individual economies using the supplied classifications.",
    )
    left, right = st.columns(2)
    regions = left.multiselect(
        "Regions", sorted(geo.region.unique()), placeholder="All regions", key="regions"
    )
    incomes = right.multiselect(
        "Income groups",
        sorted(geo.income_group.unique()),
        placeholder="All income groups",
        key="incomes",
    )
    scope = geo[
        geo.region.isin(regions or geo.region.unique())
        & geo.income_group.isin(incomes or geo.income_group.unique())
    ]
    frame = history[history.country_code.isin(scope.index)]
    snap = ranking(frame, year)
    if snap.empty:
        st.info(
            "No reported stock matches these filters. Clear a filter to broaden the sample."
        )
        return
    metrics(
        [
            ("Combined stock", money(snap.value.sum())),
            ("Coverage", f"{len(snap)} / {len(scope)}"),
        ]
    )
    st.subheader("Combined stock by region")
    bars(snap.groupby("region").value.sum().reset_index(), "region")
    trend(
        frame.groupby(["region", "year"]).value.sum().reset_index(),
        "region",
        height=390,
    )
    st.subheader("Economies in the selected regions")
    bars(snap.head(10), "country_name")
    table(
        snap[["country_name", "region", "income_group", "value", "year"]],
        f"regions_{year}",
    )


def explorer():
    header("SQL explorer", "30 GUVI questions  ·  Predefined MySQL 8 queries")
    questions = catalog()
    n = st.selectbox(
        "Question",
        list(questions),
        index=4,
        format_func=lambda n: f"{n:02}  ·  {questions[n][0]}",
        key="question",
    )
    title, why, sql = questions[n]
    st.subheader(title)
    st.write(why)
    if n in (14, 15, 17, 21, 23, 28, 30):
        st.caption(
            "Includes five PPG creditor categories, private nonguaranteed debt, short-term debt and IMF credit including SDRs. See the view for codes."
        )
    with st.expander("View definitions", expanded=n == 25):
        st.code((ROOT / "sql/views.sql").read_text(), language="sql")
    st.code(sql + ";", language="sql")
    medium, high = 10, 100
    if n == 26:
        left, right = st.columns(2)
        medium = left.number_input(
            "Medium from · USD bn",
            min_value=0,
            value=10,
            disabled=not live,
            key="medium",
        )
        high = right.number_input(
            "High from · USD bn", min_value=1, value=100, disabled=not live, key="high"
        )
        if medium >= high:
            st.warning("High must exceed medium.")
            return
    if live:
        st.caption(
            "Live MySQL · "
            + (f"Year parameter {year}" if "%(year)" in sql else "Full extract")
        )
        with st.spinner("Executing on MySQL…"):
            result = answer(n, year, medium * 10**9, high * 10**9)
        suffix = str(year)
    else:
        stamp = pd.read_csv(REPORT / "verification.csv").set_index("question").loc[n]
        suffix = str(stamp.year_parameter)
        st.info(
            f"Saved MySQL {stamp.mysql} result · {suffix} run with default thresholds. The sidebar year does not change this export."
        )
        result = pd.read_csv(
            REPORT / "results" / f"Q{n:02}.csv", keep_default_na=False, dtype=str
        )
    if n in [12, 14, 21, 25, 29]:
        bars(
            result,
            "country_name" if "country_name" in result else "indicator_code",
            "usd",
        )
    if n == 5 and not result.empty:
        metrics(
            [
                ("Combined external stock", money(float(result.usd.iloc[0]))),
                ("Reporting economies", int(result.reporters.iloc[0])),
            ]
        )
    st.caption(f"Rows returned · {len(result):,}")
    table(result, f"Q{n:02}_{suffix}")


def quality():
    header(
        "Data quality", "Source inventory and annual coverage across the full extract"
    )
    metrics(
        [
            ("Raw rows", f"{audit['raw']:,}"),
            ("Valid keys", f"{audit['valid']:,}"),
            ("Observations", f"{audit['observed']:,}"),
            ("Missing cells", f"{audit['missing_pct']:.2f}%"),
        ]
    )
    st.write(
        f"Removed {audit['invalid_ids']} invalid rows and {audit['duplicates']} duplicate rows. Trimmed identifiers and reshaped {audit['year_columns']} years. Preserved zeros and negative flows. Omitted {audit['missing']:,} blank cells. Invalid numeric cells would stop the load."
    )
    st.caption(
        f"{audit['economies']} economies  /  {audit['aggregates']} groups  /  {audit['indicators']} source indicators"
    )
    st.subheader("Annual observations")
    st.caption(
        f"After {audit['latest']}, amounts are forward-looking or unverified. These years are excluded from stock analysis."
    )
    coverage = pd.read_csv(REPORT / "coverage.csv")
    st.bar_chart(
        coverage,
        x="year",
        y=["observed", "missing"],
        color=["#264563", "#9ABCB8"],
        stack=True,
        alt="Missing cells rise sharply after the final stock year.",
    )
    table(coverage, "coverage")
    st.subheader("Metadata checks")
    st.write("No matching series metadata · " + ", ".join(audit["missing_metadata"]))
    st.write("Metadata only · " + ", ".join(audit["metadata_only"]))
    st.caption(
        f"{audit['footnotes_without_observation']:,} annual notes have no observed cell. {audit['pre_sample_footnotes']} predate the extract. Ethiopia has no supplied income group. Figures may be rounded at source."
    )
    table(pd.DataFrame(audit["files"]), "sources")


pages = [
    st.Page(fn, title=title, icon=f":material/{icon}:", url_path=path)
    for fn, title, icon, path in [
        (overview, "Global overview", "public", "overview"),
        (country, "Country analysis", "flag", "country"),
        (compare, "Country comparison", "compare_arrows", "compare"),
        (indicator, "Indicator analysis", "monitoring", "indicator"),
        (region, "Regional analysis", "map", "region"),
        (explorer, "SQL explorer", "database", "sql"),
        (quality, "Data quality", "fact_check", "quality"),
    ]
]
page = st.navigation(pages)
try:
    with st.spinner("Preparing the supplied IDS snapshot…"):
        prepare()
    audit = json.loads((REPORT / "audit.json").read_text())
    with st.sidebar:
        st.caption("REPORT SETTINGS")
        configured = mysql_configured()
        mode = st.selectbox(
            "Data source",
            ["MySQL", "Local dataset"] if configured else ["Local dataset"],
            disabled=not configured,
            key="source",
        )
        live = configured and mode == "MySQL"
        if not live:
            st.caption("Bundled IDS data · SQL results are saved MySQL exports.")
        stock = annual_changes(read_series(STOCK, live))
        year = st.selectbox(
            "Reporting year",
            sorted(stock.year.unique().tolist(), reverse=True),
            key="year",
        )
        st.caption("World Bank  /  IDS")
        st.caption("DT.DOD.DECT.CD  ·  WLD")
        st.caption("Stock totals cover reporting economies in this extract.")
    history = stock[stock.year <= year]
    current = ranking(stock, year)
    geo = (
        directory("countries", live).query("is_aggregate==0").set_index("country_code")
    )
    geo["income_group"] = geo.income_group.replace("", "Unclassified")
    names = geo.country_name.to_dict()
    codes = sorted(names, key=names.get)
    indicators = directory("indicators", live).set_index("indicator_code", drop=False)
    page.run()
except (Error, KeyError, FileNotFoundError) as exc:
    if isinstance(exc, Error) or (
        isinstance(exc, KeyError) and exc.args[0] in ["DB_USER", "DB_PASSWORD"]
    ):
        st.error(
            "MySQL is unavailable. Check the database settings and load status or select Local dataset in the sidebar."
        )
    elif isinstance(exc, FileNotFoundError):
        st.error(
            "A source or export is missing. Run the cleaning and validation commands in the README."
        )
    else:
        raise
