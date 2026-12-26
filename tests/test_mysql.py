"""Opt in only on an isolated, disposable ids_ database."""

import os
from contextlib import closing

import mysql.connector
import pytest

from src.analysis import answer, observations
from src.data_insertion import TABLES, load
from src.database_connection import connect, query
from src.validation import compare, expected

pytestmark = pytest.mark.skipif(
    os.getenv("IDS_TEST_MYSQL") != "1", reason="Dedicated MySQL test instance required"
)


@pytest.fixture(scope="module")
def reference():
    return expected(2024)


@pytest.mark.parametrize("n", range(1, 31))
def test_query(n, reference):
    compare(answer(n, 2024), reference[n])


@pytest.mark.parametrize(
    "code", ["DT.DOD.DECT.CD", "DT.DOD.DECT.GN.ZS", "DT.NTR.DLXF.CD", "DT.TDS.DECT.CD"]
)
def test_local_matches_live(code):
    assert observations(code).equals(observations(code, True))


def test_stock_window_and_cutoffs():
    assert answer(27, 2023).running_usd.iloc[-1] == answer(5, 2023).usd.iloc[0]
    assert answer(12, 2019).equals(answer(25, 2019))
    assert len(answer(26, 2024, 1, 2).band.unique()) == 1
    assert answer(12, 2032).empty


@pytest.mark.parametrize("country,error", [("IND", 1062), ("ZZZ", 1452)])
def test_constraints(country, error):
    with closing(connect()) as db, db.cursor() as cur:
        with pytest.raises(mysql.connector.IntegrityError) as exc:
            cur.execute(
                "INSERT INTO debt_data VALUES (%s,'WLD','DT.DOD.DECT.CD',2024,0)",
                (country,),
            )
        db.rollback()
        assert exc.value.errno == error


@pytest.mark.skipif(
    os.getenv("IDS_TEST_RELOAD") != "1", reason="Explicit reload opt-in required"
)
def test_reload():
    def counts():
        return [int(query(f"SELECT COUNT(*) FROM {t}").iat[0, 0]) for t in TABLES]

    before = counts()
    old = answer(5, 2024)
    load()
    assert counts() == before == [134, 1, 577, 375, 2673, 1345046]
    assert answer(5, 2024).equals(old)
