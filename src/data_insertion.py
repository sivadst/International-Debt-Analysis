"""Initialize a dedicated MySQL schema and replace its project rows atomically."""

from contextlib import closing
from decimal import Decimal
from zipfile import ZipFile

import pandas as pd

from src.data_cleaning import CLEAN, ROOT
from src.database_connection import connect, database

TABLES = [
    "countries",
    "counterpart_area",
    "indicators",
    "country_series_notes",
    "footnotes",
    "debt_data",
]


def script(cur, filename):
    for statement in (ROOT / "sql" / filename).read_text().split(";"):
        if statement.strip():
            cur.execute(statement)


def read_batches(table):
    if table != "debt_data":
        yield pd.read_csv(CLEAN / f"{table}.csv", keep_default_na=False)
        return
    with ZipFile(CLEAN / "debt_data.zip") as archive:
        for name in archive.namelist():
            with archive.open(name) as handle:
                yield pd.read_csv(
                    handle, converters={"value": Decimal}, keep_default_na=False
                )


def insert(cur, table):
    batches = read_batches(table)
    first = next(batches)
    fields = first.columns
    from itertools import chain

    expected = 0
    sql = f"INSERT INTO {table} ({','.join(fields)}) VALUES ({','.join(['%s'] * len(fields))})"
    for batch in chain([first], batches):
        expected += len(batch)
        rows = list(batch.itertuples(index=False, name=None))
        cur.executemany(sql, rows)
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    count = cur.fetchone()[0]
    if count != expected:
        raise ValueError(f"Count mismatch for {table}")
    print(table, count, flush=True)


def load():
    with closing(connect(server=True)) as db, db.cursor() as cur:
        cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{database()}` CHARACTER SET utf8mb4"
        )
        db.database = database()
        print("MySQL", db.server_info, flush=True)
        script(cur, "schema.sql")
        script(cur, "views.sql")
        db.start_transaction()
        try:
            for name in reversed(TABLES):
                cur.execute(f"DELETE FROM {name}")
            for name in TABLES:
                insert(cur, name)
            db.commit()
        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    load()
