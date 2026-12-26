"""Cross-check every answer against a direct reading of the original wide file."""

import json
from decimal import Decimal
from itertools import accumulate

import pandas as pd

from src.analysis import COMPONENTS, answer, catalog
from src.data_cleaning import (
    FILES,
    KEY,
    RAW,
    REPORT,
    STOCK,
    clean_wide,
    melt,
    read_source,
)
from src.database_connection import query


def expected(year):
    raw = read_source(RAW / FILES[0])[0]
    geo = read_source(RAW / FILES[1])[0]
    wide, _ = clean_wide(raw)
    years = [c for c in wide if c.isdigit()]
    count = wide[years].ne("").sum(axis=1)
    country, code = "country_code", "indicator_code"
    sample = wide[wide.country_code.isin(geo.loc[geo.region != "", "code"])]
    by_country = count.loc[sample.index].groupby(sample.country_code)
    first = wide.sort_values(KEY).head(20)
    stock = sample[
        (sample.indicator_code == STOCK) & (sample.counterpart_area_code == "WLD")
    ]
    history = melt(stock, [y for y in years if int(y) <= year]).groupby(country).value
    selected = sample[
        (sample[str(year)] != "") & (sample.counterpart_area_code == "WLD")
    ].copy()
    selected["usd"] = selected[str(year)].map(Decimal)
    s = selected.loc[selected.indicator_code == STOCK, [country, "country_name", "usd"]]
    top = s.sort_values(["usd", country], ascending=[False, True])
    c = selected.loc[selected.indicator_code.isin(COMPONENTS), [country, code, "usd"]]
    totals = (
        c.groupby(code)
        .usd.agg(reporters="size", usd="sum")
        .reset_index()
        .sort_values(["usd", code], ascending=[False, True])
    )
    total = s.usd.sum()
    mean = total / len(s)
    shares = top.assign(share_pct=top.usd.map(lambda x: x * 100 / total))
    leaders = (
        c.sort_values([code, "usd", country], ascending=[True, False, True])
        .groupby(code)
        .head(3)
        .copy()
    )
    leaders["place_no"] = leaders.groupby(code).cumcount() + 1
    bands = top[[country, "usd"]].assign(
        band=top.usd.map(
            lambda x: (
                "High Debt"
                if x >= 10**11
                else "Medium Debt"
                if x >= 10**10
                else "Low Debt"
            )
        )
    )
    above = totals.assign(
        mean_usd=[a / int(b) for a, b in zip(totals.usd, totals.reporters)]
    )
    winners = (
        c[c.usd > 0]
        .sort_values(["usd", code], ascending=[False, True])
        .drop_duplicates(country)
    )
    return {
        1: sample[["country_name"]].drop_duplicates(),
        2: pd.DataFrame({"economies": [sample.country_code.nunique()]}),
        3: pd.DataFrame({"indicators": [wide.indicator_code.nunique()]}),
        4: melt(first, years).head(10),
        5: pd.DataFrame({"reporters": [len(s)], "usd": [total]}),
        6: wide[["indicator_name"]].drop_duplicates(),
        7: by_country.sum().reset_index(name="observations"),
        8: top[top.usd > 10**9],
        9: pd.DataFrame(
            {
                "minimum_usd": [s.usd.min()],
                "maximum_usd": [s.usd.max()],
                "mean_usd": [mean],
            }
        ),
        10: pd.DataFrame({"observations": [count.sum()]}),
        11: s,
        12: top.head(10),
        13: history.apply(lambda a: sum(a) / len(a)).reset_index(name="mean_usd"),
        14: totals,
        15: totals.head(1),
        16: s.sort_values(["usd", country]).head(1),
        17: c,
        18: sample[count.loc[sample.index] > 0]
        .groupby(country)
        .indicator_code.nunique()
        .reset_index(name="indicators"),
        19: top[top.usd > mean],
        20: top.assign(
            debt_rank=top.usd.rank(method="dense", ascending=False).astype(int)
        ),
        21: totals.head(5),
        22: shares,
        23: leaders[[code, country, "usd", "place_no"]],
        24: (history.max() - history.min()).reset_index(name="range_usd"),
        25: top.head(10),
        26: bands,
        27: top[[country, "usd"]].assign(running_usd=list(accumulate(top.usd))),
        28: above.loc[above.mean_usd > c.usd.sum() / len(c), [code, "mean_usd"]],
        29: shares[shares.share_pct > 5],
        30: winners,
    }


def compare(actual, reference):
    assert list(actual) == list(reference) and len(actual) == len(reference)
    for left, right in zip(
        sorted(actual.itertuples(index=False, name=None)),
        sorted(reference.itertuples(index=False, name=None)),
    ):
        for a, b in zip(left, right):
            if isinstance(a, Decimal):
                assert abs(a - Decimal(str(b))) < Decimal("1e-12"), (a, b)
            else:
                assert a == b, (a, b)


def export():
    year = json.loads((REPORT / "audit.json").read_text())["latest"]
    ref = expected(year)
    version = query("SELECT VERSION()").iat[0, 0]
    results = REPORT / "results"
    results.mkdir(exist_ok=True)
    log = []
    for n in catalog():
        frame = answer(n, year)
        compare(frame, ref[n])
        frame.to_csv(results / f"Q{n:02}.csv", index=False, lineterminator="\n")
        log.append(
            dict(
                question=n,
                rows=len(frame),
                mysql=version,
                year_parameter=year,
                pandas="pass",
            )
        )
        print(n, len(frame), flush=True)
    pd.DataFrame(log).to_csv(
        REPORT / "verification.csv", index=False, lineterminator="\n"
    )


if __name__ == "__main__":
    export()
