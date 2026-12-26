"""One allowlist for the evaluator, the dashboard and the test suite."""

import re
from decimal import Decimal
from zipfile import ZipFile

import pandas as pd

from src.data_cleaning import CLEAN, ROOT, STOCK
from src.database_connection import query

COMPONENTS = [
    f"DT.DOD.{part}.CD" for part in "BLAT MLAT PBND PCBK PROP DPNG DSTC DIMF".split()
]


def catalog():
    result = {}
    for level in ["basic", "intermediate", "advanced"]:
        text = (ROOT / "sql" / f"{level}_queries.sql").read_text(encoding="utf8")
        for num, title, why, sql in re.findall(
            r"-- Q(\d+) (.+?)\n-- (.+?)\n([^;]+);", text
        ):
            result[int(num)] = (title, why, sql)
    return result


def answer(n, year, medium=10**10, high=10**11):
    if not 0 <= medium < high:
        raise ValueError("Thresholds must increase")
    return query(
        catalog()[n][2], dict(year=int(year), medium=int(medium), high=int(high))
    )


def dimension(name, live=False):
    if name not in ("countries", "indicators", "country_series_notes", "footnotes"):
        raise ValueError("Unknown dimension")
    if live:
        return query(f"SELECT * FROM {name}")
    return pd.read_csv(CLEAN / f"{name}.csv", keep_default_na=False)


def observations(code=STOCK, live=False):
    if live:
        data = query(
            """SELECT d.country_code,d.year,d.value FROM debt_data d
            JOIN countries c USING(country_code) WHERE c.is_aggregate=0
            AND d.counterpart_area_code='WLD' AND d.indicator_code=%s""",
            (code,),
        )
    else:
        with ZipFile(CLEAN / "debt_data.zip") as z:
            with z.open(code + ".csv") as f:
                data = pd.read_csv(
                    f, converters={"value": Decimal}, keep_default_na=False
                )
        data = data.loc[
            data.counterpart_area_code == "WLD", ["country_code", "year", "value"]
        ]
    geo = dimension("countries", live).query("is_aggregate==0")
    geo["income_group"] = geo.income_group.replace("", "Unclassified")
    return data.merge(geo, on="country_code", validate="m:1").sort_values(
        ["country_code", "year"], ignore_index=True
    )


def ranking(frame, year):
    return frame.loc[frame.year == year].sort_values(
        ["value", "country_code"], ascending=[False, True]
    )


def annual_changes(frame):
    frame = frame.sort_values(["country_code", "year"]).copy()
    past = frame.groupby("country_code")
    previous = past.value.shift().astype(float)
    available = past.year.diff().eq(1) & previous.ne(0)
    frame["change_pct"] = (
        frame.value.astype(float) / previous.where(available) - 1
    ) * 100
    return frame
