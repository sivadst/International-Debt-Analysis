"""Rebuild exact decimal facts, codebooks and reconciliation from five IDS files."""

import hashlib
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW, CLEAN, REPORT = DATA / "raw", DATA / "processed", DATA / "reports"
FILES = [
    "IDS_ALLCountries_Data.csv",
    "IDS_CountryMetaData.csv",
    "IDS_SeriesMetaData.csv",
    "IDS_FootNoteMetaData.csv",
    "Country-Series - Metadata.csv",
]
KEY = ["country_code", "counterpart_area_code", "indicator_code"]
STOCK = "DT.DOD.DECT.CD"


def read_source(path):
    for encoding in ["utf-8-sig", "cp1252"]:
        try:
            frame = pd.read_csv(
                path, encoding=encoding, dtype=str, keep_default_na=False
            )
            frame.columns = [
                re.sub(r"\W+", "_", c.strip().lower()) for c in frame.columns
            ]
            return frame.apply(lambda col: col.str.strip()), encoding
        except UnicodeDecodeError:
            if encoding == "cp1252":
                raise


def unique(frame, keys):
    distinct = frame.drop_duplicates()
    if distinct.duplicated(keys).any():
        raise ValueError(f"Conflicting rows for {keys}")
    return distinct


def clean_wide(raw):
    raw = raw.rename(
        columns={"series_code": "indicator_code", "series_name": "indicator_name"}
    )
    valid = (
        raw.country_code.str.fullmatch("[A-Z0-9]{3}")
        & raw.counterpart_area_code.str.fullmatch("[A-Z0-9]{3}")
        & raw.indicator_code.str.fullmatch(r"[A-Z0-9]+(?:\.[A-Z0-9]+)+")
    )
    return unique(raw[valid], KEY), raw[~valid]


def number(token):
    try:
        value = Decimal(token)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid number {token!r}") from exc
    if (
        not value.is_finite()
        or "_" in token
        or value.adjusted() >= 18
        or value.as_tuple().exponent < -16
    ):
        raise ValueError(f"Not representable as DECIMAL(34,16): {token!r}")
    return value


def melt(wide, years):
    long = wide.melt(id_vars=KEY, value_vars=years, var_name="year", value_name="value")
    observed = long.loc[long.value.ne("") & long.value.notna()].copy()
    observed["year"] = observed.year.astype(int)
    observed["value"] = observed.value.map(number)
    return observed.sort_values(KEY + ["year"], ignore_index=True)


def classify(row):
    code = row.indicator_code
    family = code.split(".")[1]
    category = {
        "DOD": "Debt stock",
        "AMT": "Principal repayment",
        "TDS": "Debt service",
        "INT": "Interest",
        "NFL": "Net flow",
        "NTR": "Net transfer",
        "COM": "Commitment",
        "DIS": "Disbursement",
        "UND": "Undisbursed",
        "AXA": "Principal arrears",
        "IXA": "Interest arrears",
    }.get(family, "Restructuring" if code.startswith("DT.") else "Macroeconomy")
    unit = "Current USD"
    if "%" in row.indicator_name or code.endswith(".ZS"):
        unit, category = "%", "Ratio or rate"
    elif family in ("MAT", "GPA"):
        unit, category = "Years", "Loan terms"
    elif code.endswith(".MO"):
        unit, category = "Months", "Reserve coverage"
    elif code == "SP.POP.TOTL":
        unit, category = "People", "Population"
    elif ".PC." in code:
        unit, category = "USD per person", "Per capita"
    elif code.endswith(".CG") or ".RSDL." in code or ".MDRI." in code:
        category = "Adjustment or change"
    elif "PVLX" in code:
        category = "Present value"
    elif not code.endswith(".CD") and "US$" not in row.indicator_name:
        unit, category = "Unverified", "Other"
    policy = "Display separately"
    if (
        unit == "Current USD"
        and row.aggregation_method == "Sum"
        and category == "Debt stock"
    ):
        policy = "One series, year and area across economies"
    return unit, category, policy


def notes(frame):
    out = pd.DataFrame()
    for column, target in [
        ("country_code", "country_code"),
        ("series_code", "indicator_code"),
    ]:
        out[target] = frame[column].str.extract(r"\(([A-Z0-9.]+)\)$")[0]
    keys = list(out.columns)
    if "time_code" in frame:
        out["year"] = frame.time_code.str.extract(r"^(\d{4}) \(YR\1\)$")[0].astype(int)
        keys.append("year")
    out["description"] = frame.description
    if out.isna().any().any():
        raise ValueError("Unrecognized note identifier")
    return unique(out, keys)


def build():
    for folder in [RAW, CLEAN, REPORT]:
        folder.mkdir(parents=True, exist_ok=True)
    if not any((RAW / name).exists() for name in FILES) and (DATA / "ids.zip").exists():
        with ZipFile(DATA / "ids.zip") as archive:
            for name in FILES:
                (RAW / name).write_bytes(archive.read(name))
    missing = [name for name in FILES if not (RAW / name).exists()]
    if missing:
        raise FileNotFoundError(", ".join(missing))
    inventory, frames = [], []
    for name in FILES:
        path = RAW / name
        frame, enc = read_source(path)
        frames.append(frame)
        inventory.append(
            dict(
                file=name,
                rows=len(frame),
                columns=len(frame.columns),
                encoding=enc,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            )
        )
    raw, geo, series, annual, pair = frames
    wide, rejected = clean_wide(raw)
    years = [c for c in wide if re.fullmatch(r"\d{4}", c)]
    facts = melt(wide, years)
    countries = unique(wide[["country_code", "country_name"]], ["country_code"]).merge(
        geo.rename(columns={"code": "country_code"})[
            ["country_code", "region", "income_group", "currency_unit", "long_name"]
        ],
        on="country_code",
        how="outer",
        validate="1:1",
    )
    if (
        countries.isna().any().any()
        or ((countries.region == "") & (countries.income_group != "")).any()
    ):
        raise ValueError("Review geography classification")
    countries["is_aggregate"] = (countries.region == "").astype(int)
    areas = unique(
        wide[["counterpart_area_code", "counterpart_area_name"]],
        ["counterpart_area_code"],
    )
    main = unique(wide[["indicator_code", "indicator_name"]], ["indicator_code"])
    series = series.rename(
        columns={"code": "indicator_code", "indicator_name": "metadata_name"}
    )
    indicators = main.merge(
        series, on="indicator_code", how="outer", validate="1:1", indicator=True
    )
    indicators["metadata_status"] = (
        indicators.pop("_merge")
        .map(
            {
                "both": "Matched",
                "left_only": "Missing definition",
                "right_only": "Metadata only",
            }
        )
        .astype(str)
    )
    indicators["indicator_name"] = indicators.indicator_name.fillna(
        indicators.metadata_name
    )
    indicators["definition"] = indicators.long_definition.replace("", pd.NA).fillna(
        indicators.short_definition
    )
    indicators[["unit", "financial_category", "aggregation_policy"]] = indicators.apply(
        classify, axis=1, result_type="expand"
    )
    indicators = indicators[
        [
            "indicator_code",
            "indicator_name",
            "definition",
            "topic",
            "unit",
            "financial_category",
            "aggregation_policy",
            "metadata_status",
            "aggregation_method",
        ]
    ]
    foot, country_notes = notes(annual), notes(pair)
    for frame in [foot, country_notes]:
        if (
            not frame.country_code.isin(countries.country_code).all()
            or not frame.indicator_code.isin(indicators.indicator_code).all()
        ):
            raise ValueError("Unresolved note reference")
    # WLD is the creditor area. Group rows are never members of our sample.
    stock = facts[
        (facts.indicator_code == STOCK)
        & (facts.counterpart_area_code == "WLD")
        & facts.country_code.isin(
            countries.loc[countries.is_aggregate == 0, "country_code"]
        )
    ]
    latest = int(stock.year.max())
    if latest > foot.year.max():
        raise ValueError(
            "Review release date before treating later stocks as historical"
        )
    coverage = (
        facts.groupby("year")
        .size()
        .reindex(map(int, years), fill_value=0)
        .rename("observed")
        .to_frame()
    )
    coverage["missing"] = len(wide) - coverage.observed
    coverage["reporters"] = (
        stock.groupby("year").size().reindex(coverage.index, fill_value=0)
    )
    coverage["period"] = [
        "Historical" if year <= latest else "Forward / unverified"
        for year in coverage.index
    ]
    empty = len(wide) * len(years) - len(facts)
    issue = indicators.metadata_status
    note_keys = ["country_code", "indicator_code"]

    def unmatched(a, b, keys):
        return (
            a.merge(b[keys].drop_duplicates(), on=keys, how="left", indicator=True)
            .query("_merge=='left_only'")
            .drop(columns="_merge")
        )

    loose_foot = unmatched(foot, facts, note_keys + ["year"])
    loose_pair = unmatched(country_notes, wide, note_keys)
    audit = dict(
        files=inventory,
        raw=len(raw),
        invalid_ids=len(rejected),
        duplicates=len(raw) - len(rejected) - len(wide),
        valid=len(wide),
        year_columns=len(years),
        observed=len(facts),
        missing=empty,
        missing_pct=round(100 * empty / (len(wide) * len(years)), 5),
        invalid_numbers=0,
        economies=int((countries.is_aggregate == 0).sum()),
        aggregates=int(countries.is_aggregate.sum()),
        counterparts=areas.counterpart_area_code.tolist(),
        indicators=len(main),
        latest=latest,
        missing_metadata=indicators.loc[
            issue == "Missing definition", "indicator_code"
        ].tolist(),
        metadata_only=indicators.loc[
            issue == "Metadata only", "indicator_code"
        ].tolist(),
        footnotes_without_observation=len(loose_foot),
        notes_without_wide_row=len(loose_pair),
        pre_sample_footnotes=int((foot.year < int(years[0])).sum()),
        forward_families=sorted(
            facts.loc[facts.year > latest, "indicator_code"].str[:6].unique().tolist()
        ),
    )
    for name, frame in {
        "countries": countries,
        "counterpart_area": areas,
        "indicators": indicators,
        "footnotes": foot,
        "country_series_notes": country_notes,
    }.items():
        frame.to_csv(CLEAN / f"{name}.csv", index=False, lineterminator="\n")
    # One CSV per series lets the local app read only the selected indicator.
    with ZipFile(CLEAN / "debt_data.zip", "w") as archive:
        for code, part in facts.groupby("indicator_code"):
            archive.writestr(
                ZipInfo(code + ".csv"),
                part.to_csv(index=False, lineterminator="\n"),
                compress_type=ZIP_DEFLATED,
            )
    for name, frame in {
        "coverage": coverage.reset_index(),
        "rejected": rejected,
        "series_gaps": indicators[issue != "Matched"],
        "unmatched_footnotes": loose_foot,
        "unmatched_notes": loose_pair,
    }.items():
        frame.to_csv(REPORT / f"{name}.csv", index=False, lineterminator="\n")
    (REPORT / "audit.json").write_text(
        json.dumps(audit, indent=2) + "\n", encoding="utf8"
    )
    return audit


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
