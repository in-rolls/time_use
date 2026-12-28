# /// script
# requires-python = ">=3.10"
# dependencies = ["duckdb==2.0.1"]
# ///
"""Reconstruct complete person-days and check the national published means."""

import csv
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve

import duckdb
from paths import DAYS, RAW, SOURCE

SHA256 = "5c706a335ccf3052c7496b2f0734b396374b61e4d122ab595a2653420e63b194"
URL = (
    "https://raw.githubusercontent.com/Vonter/india-timeuse-survey/"
    "350335dd78e6f8f82694b600fca932615cde994f/data/timeuse.parquet"
)


def verify(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"Unexpected SHA-256 for {path}")


def fetch_source():
    if SOURCE.exists():
        verify(SOURCE)
        return
    SOURCE.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=SOURCE.parent) as work:
        extract = Path(work) / SOURCE.name
        urlretrieve(URL, extract)
        verify(extract)
        extract.replace(SOURCE)


def check_data(db):
    raw = db.execute("SELECT count(*) FROM diaries").fetchone()[0]
    counts = db.execute(
        """SELECT count(*), count(DISTINCT person),
                  count(*) FILTER (WHERE abs(all_minutes - 1440) > 0.00001
                                   OR all_minutes IS NULL
                                   OR weight IS NULL OR weight <= 0)
           FROM days""",
    ).fetchone()
    if raw != 10211478 or counts != (450457, 450457, 0):
        raise ValueError(f"Unexpected input or incomplete diaries: {raw}, {counts}")
    with (RAW / "published.tsv").open() as f:
        benchmarks = {
            r["activity"]: r
            for r in csv.DictReader(f, delimiter="\t")
            if r["source"] == "in24"
        }
    activities = {
        "sleep": "Sleep",
        "domestic": "Domestic work",
        "hygiene": "Hygiene or grooming",
        "eating": "Eating",
        "social_community": "Socializing incl. community and religion",
    }
    for column, activity in activities.items():
        rows = db.execute(
            f"""SELECT gender, weighted_avg({column}, weight)
                FROM days WHERE gender IN ('male','female') GROUP BY gender"""
        ).fetchall()
        for gender, mean in rows:
            if round(mean) != int(benchmarks[activity][gender]):
                raise ValueError(
                    f"Official benchmark mismatch: {gender} {activity} {mean}"
                )


def prepare():
    fetch_source()
    DAYS.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=DAYS.parent) as work:
        target = Path(work) / DAYS.name
        with duckdb.connect(str(target), config={"threads": 4}) as db:
            db.read_parquet(str(SOURCE)).create_view("diaries")
            db.read_csv(
                str(RAW / "india_2024_activity_codes.csv"), all_varchar=True
            ).create_view("labels")
            db.execute(Path(__file__).with_name("diary_days.sql").read_text())
            check_data(db)
        target.replace(DAYS)


if __name__ == "__main__":
    prepare()
