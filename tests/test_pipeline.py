import hashlib
import json
from decimal import Decimal
from zipfile import ZipFile

import pandas as pd
import pytest

from src.analysis import annual_changes, catalog, dimension, observations, ranking
from src.data_cleaning import (
    DATA,
    FILES,
    KEY,
    RAW,
    REPORT,
    STOCK,
    clean_wide,
    melt,
    notes,
    number,
    read_source,
)
from src.validation import compare, expected


@pytest.fixture(scope="module")
def sources():
    return [read_source(RAW / name)[0] for name in FILES]


def test_sources_and_sha(sources):
    audit = json.loads((REPORT / "audit.json").read_text())
    assert [len(f) for f in sources] == [62983, 134, 574, 2673, 375]
    with ZipFile(DATA / "ids.zip") as z:
        for f in audit["files"]:
            assert hashlib.sha256(z.read(f["file"])).hexdigest() == f["sha256"]
            assert z.read(f["file"]) == (RAW / f["file"]).read_bytes()


@pytest.mark.parametrize("encoding", ["cp1252", "utf-8-sig"])
def test_decode_and_strip(tmp_path, encoding):
    sample = tmp_path / "encoding.csv"
    sample.write_text(
        " Country Code ,Series Code,Counterpart-Area Name\nIND  , A.B  ,Café\n",
        encoding=encoding,
    )
    frame, actual = read_source(sample)
    assert actual == encoding
    assert frame.iloc[0].to_dict() == dict(
        country_code="IND", series_code="A.B", counterpart_area_name="Café"
    )


def test_keys_and_reconciliation(sources):
    raw = sources[0]
    good, bad = clean_wide(raw)
    assert len(good) == 62978 and len(bad) == 5 and len(raw) == len(good) + len(bad)
    assert not good.duplicated(KEY).any()
    assert good.counterpart_area_code.unique().tolist() == ["WLD"]
    annual = pd.read_csv(REPORT / "coverage.csv")
    assert (annual.observed + annual.missing == len(good)).all()
    assert (annual.observed.sum(), annual.missing.sum()) == (1345046, 733228)
    assert annual.loc[annual.reporters > 0, "year"].max() == 2024


def test_duplicate_policy(sources):
    one = sources[0].head(1)
    assert len(clean_wide(pd.concat([one, one]))[0]) == 1
    with pytest.raises(ValueError, match="Conflicting"):
        clean_wide(pd.concat([one, one.assign(**{"2000": "77"})]))


def test_melt_preserves_decimal_and_sign(sources):
    one = clean_wide(sources[0].head(1))[0].copy()
    years = ["2000", "2001", "2002", "2003"]
    one[years] = ["0", "", "-2.1234567890123456", "2.42E+12"]
    got = melt(one, years)
    assert got.year.tolist() == [2000, 2002, 2003]
    assert got.value.tolist() == [0, Decimal("-2.1234567890123456"), 2420000000000]
    assert (observations("DT.NTR.DLXF.CD").value < 0).any()


@pytest.mark.parametrize("bad", ["NaN", "3.2.1", "Inf", "1e-20", "2e20", "1_2"])
def test_invalid_numbers_fail_closed(bad):
    with pytest.raises(ValueError):
        number(bad)


def test_notes_and_codebook(sources):
    codes = dimension("indicators")
    assert set(
        codes.loc[codes.metadata_status == "Missing definition", "indicator_code"]
    ) == {"DT.INT.DIMF.US.CD", "DT.INT.DSDR.CD", "DT.DOD.DIMF.US.CD"}
    assert list(
        codes.loc[codes.metadata_status == "Metadata only", "indicator_code"]
    ) == ["DT.NFL.NEBR.CD"]
    for frame in sources[3:]:
        parsed = notes(frame)
        assert parsed.indicator_code.isin(codes.indicator_code).all()
        assert parsed.country_code.isin(dimension("countries").country_code).all()
    assert len(notes(sources[3])) == 2673
    assert notes(sources[3]).year.min() == 1970


def test_stock_only(sources):
    series = observations()
    sample = ranking(series, 2024)
    assert len(sample) == sample.country_code.nunique() == 120
    assert not set(sample.country_code) & set(
        dimension("countries").query("is_aggregate==1").country_code
    )
    assert sample.value.sum() == Decimal("8939920662152")
    assert sample.country_code.head(5).tolist() == ["CHN", "IND", "BRA", "MEX", "TUR"]
    assert sample.country_code.iloc[-1] == "TON"
    assert ranking(series, 2032).empty
    assert sample.set_index("country_code").loc["ETH", "income_group"] == "Unclassified"
    # A component, a ratio, a service flow and a different year exist for the same reporter.
    india = sources[0][sources[0].country_code == "IND"].set_index("series_code")
    for code in ["DT.DOD.DPPG.CD", "DT.DOD.DECT.GN.ZS", "DT.TDS.DECT.CD"]:
        assert Decimal(india.at[code, "2024"]) > 0
    assert Decimal(india.at[STOCK, "2023"]) > 0
    assert sample.set_index("country_code").at["IND", "value"] == Decimal(
        india.at[STOCK, "2024"]
    )


def test_change_needs_consecutive_nonzero_base():
    frame = pd.DataFrame(
        dict(
            country_code=["IND"] * 4, year=[2001, 2003, 2004, 2005], value=[9, 0, 2, 3]
        )
    )
    pct = annual_changes(frame).change_pct
    assert pct.iloc[:3].isna().all() and pct.iloc[-1] == 50


@pytest.fixture(scope="module")
def reference():
    return expected(2024)


@pytest.mark.parametrize("n", range(1, 31))
def test_saved_mysql_results(n, reference):
    assert len(catalog()) == 30
    ref = reference[n]
    values = {c: Decimal for c in ref if isinstance(ref[c].iloc[0], Decimal)}
    table = pd.read_csv(
        REPORT / "results" / f"Q{n:02}.csv", converters=values, keep_default_na=False
    )
    compare(table, ref)
