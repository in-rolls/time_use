# /// script
# requires-python = ">=3.10"
# dependencies = ["duckdb==2.0.1"]
# ///
"""Summarize India's 2024 weighted diary distributions from a pinned extract."""

import argparse
import csv
import hashlib
import io
from itertools import accumulate, groupby
from math import sqrt
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "data/local/india_2024.parquet"
SHA256 = "5c706a335ccf3052c7496b2f0734b396374b61e4d122ab595a2653420e63b194"
ACTIVITIES = (
    "sleep, night_sleep, naps, domestic, conversation, social_community, "
    "hygiene, eating"
)


def histogram_summary(points):
    """Weighted quantiles use the smallest value reaching the requested share."""
    values, weights = zip(*points)
    total = sum(weights)
    cumulative = [value / total for value in accumulate(weights)]
    mean = sum(x * w for x, w in points) / total
    sd = sqrt(sum((x - mean) ** 2 * w for x, w in points) / total)
    skew = sum((x - mean) ** 3 * w for x, w in points) / (total * sd**3)
    zeros = weights[0] if values[0] == 0 else 0
    full_hours = sum(w for x, w in points if x > 0 and x % 60 == 0)
    quantiles = [
        next(x for x, c in zip(values, cumulative) if c >= q)
        for q in (0.1, 0.25, 0.5, 0.75, 0.9)
    ]
    return [
        mean,
        *quantiles,
        100 * zeros / total,
        sd,
        skew,
        100 * full_hours / (total - zeros),
    ]


def check_data(db):
    raw = db.execute("SELECT count(*) FROM diaries").fetchone()[0]
    counts = db.execute(
        """SELECT count(*), count(DISTINCT person),
                  count(*) FILTER (WHERE abs(all_minutes - 1440) > 0.00001
                                   OR weight <= 0)
           FROM days"""
    ).fetchone()
    if raw != 10211478 or counts != (450457, 450457, 0):
        raise ValueError(f"Unexpected input or incomplete diaries: {raw}, {counts}")
    with (ROOT / "data/published.tsv").open() as f:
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


def csv_text(header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buf.getvalue()


def analyze():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Input differs from the documented release")
    db = duckdb.connect(config={"threads": 4})
    db.read_parquet(str(SOURCE)).create_view("diaries")
    db.read_csv(
        str(ROOT / "data/india_2024_activity_codes.csv"), all_varchar=True
    ).create_view("labels")
    db.execute((ROOT / "diary_days.sql").read_text())
    check_data(db)

    dist = []
    hist = []
    groups = {
        "ages_6_plus": "true",
        "ages_15_to_59": "age BETWEEN 15 AND 59",
        "self_report_6_plus": "self_report",
        "proxy_report_6_plus": "NOT self_report",
    }
    for sample, clause in groups.items():
        rows = db.execute(
            f"""WITH selected AS (
                  SELECT gender, weight, {ACTIVITIES} FROM days
                  WHERE gender IN ('male','female') AND {clause}
                ), long AS (UNPIVOT selected ON {ACTIVITIES}
                            INTO NAME activity VALUE minutes)
                SELECT gender, activity, minutes, sum(weight), count(*)
                FROM long GROUP BY ALL ORDER BY gender, activity, minutes"""
        ).fetchall()
        for (gender, activity), items in groupby(rows, key=lambda r: r[:2]):
            items = list(items)
            points = [(r[2], r[3]) for r in items]
            metrics = histogram_summary(points)
            dist.append(
                [
                    sample,
                    gender,
                    activity,
                    sum(r[4] for r in items),
                    *(f"{v:.2f}" for v in metrics),
                ]
            )
            if sample == "ages_6_plus":
                total = sum(w for _, w in points)
                hist.extend(
                    [gender, activity, x, f"{100*w/total:.6f}"] for x, w in points
                )

    couples = db.execute(
        """WITH pairs AS (
             SELECT first(weight) AS w,
                    max(sleep) FILTER (WHERE gender='female')
                      - max(sleep) FILTER (WHERE gender='male') AS gap
             FROM days WHERE relation_to_head IN ('self','spouse of head')
             GROUP BY person[1], person[2]
             HAVING count(*)=2 AND count(DISTINCT relation_to_head)=2
               AND count_if(gender='female')=1 AND count_if(gender='male')=1
               AND min(age)>=18 AND bool_and(marital_status='currently married')
               AND count(DISTINCT day_of_week)=1 AND count(DISTINCT weight)=1
           )
           SELECT count(*), weighted_avg(gap,w), weighted_avg(abs(gap),w),
                  100*weighted_avg((gap=0)::INT,w),
                  100*weighted_avg((gap>=60)::INT,w),
                  100*weighted_avg((gap<=-60)::INT,w)
           FROM pairs"""
    ).fetchone()
    return {
        "distributions_2024.csv": csv_text(
            [
                "sample",
                "sex",
                "activity",
                "diaries",
                "mean",
                "p10",
                "p25",
                "median",
                "p75",
                "p90",
                "zero_pct",
                "sd",
                "skewness",
                "whole_hour_pct_among_positive",
            ],
            dist,
        ),
        "histogram_2024.csv": csv_text(
            ["sex", "activity", "minutes", "weighted_pct"], hist
        ),
        "couples_2024.csv": csv_text(
            [
                "pairs",
                "mean_female_minus_male",
                "mean_absolute_gap",
                "equal_pct",
                "female_60_plus_more_pct",
                "male_60_plus_more_pct",
            ],
            [[couples[0], *(f"{v:.2f}" for v in couples[1:])]],
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    for_check = parser.parse_args().check
    for filename, output in analyze().items():
        path = ROOT / filename
        if for_check:
            if path.read_text() != output:
                raise SystemExit(f"Regenerate {filename}")
        else:
            path.write_text(output)
