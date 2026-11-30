"""Convert published female and male survey means to daily minute gaps."""

import csv
from decimal import Decimal
from itertools import groupby

from paths import RAW

MINUTES = Decimal(60)


def read_rows(filename):
    with (RAW / filename).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src, delimiter="\t"))


def daily_minutes(raw, unit):
    if unit == "h:mm/day":
        hours, minutes = map(int, raw.split(":"))
        if hours < 0 or not 0 <= minutes < 60:
            raise ValueError(f"Invalid clock time {raw}")
        return Decimal(hours * 60 + minutes)
    value = Decimal(raw)
    if unit == "h/week":
        return value * MINUTES / 7
    if unit == "h/day":
        return value * MINUTES
    if unit == "min/day":
        return value
    raise ValueError(f"Unknown unit {unit}")


def estimates():
    sources = read_rows("sources.tsv")
    by_id = {row["source"]: row for row in sources}
    if len(by_id) != len(sources):
        raise ValueError("Duplicate source ID")
    results = []
    seen = set()
    for row in read_rows("published.tsv"):
        source = by_id[row["source"]]
        key = row["source"], row["activity"]
        if key in seen or row["denominator"] not in {"population", "participants"}:
            raise ValueError(f"Check row {key}")
        seen.add(key)
        female, male = (daily_minutes(row[s], row["unit"]) for s in ("female", "male"))
        if not all(0 <= val <= 1440 for val in (female, male)):
            raise ValueError(f"Outside the 24-hour day: {key}")
        results.append(
            dict(
                **source,
                activity=row["activity"],
                source_label=row["source_label"],
                table=row["table"],
                denominator=row["denominator"],
                female_min=female,
                male_min=male,
                gap_min=female - male,
            )
        )
    # Eurostat publishes two disjoint social-life rows for this UK wave.
    parts = [
        r for r in results if r["source"] == "uk14" and r["table"] in {"AC51A", "AC51B"}
    ]
    if {r["table"] for r in parts} != {"AC51A", "AC51B"} or len(parts) != 2:
        raise ValueError("Missing or duplicated UK social-life component")
    social = dict(
        parts[0],
        activity="Socializing",
        source_label="Visiting and feasts + other social life",
        table="AC51A + AC51B",
    )
    for field in ("female_min", "male_min", "gap_min"):
        social[field] = sum(r[field] for r in parts)
    results.append(social)
    order = {source: i for i, source in enumerate(by_id)}
    return sorted(results, key=lambda r: (order[r["source"]], r["activity"]))


BROAD_SOCIAL = "Socializing incl. community and religion"
INDIA_ACTIVITIES = [
    ("Sleep", "Sleep"),
    ("Hygiene or grooming", "Personal hygiene"),
    ("Eating", "Eating and drinking"),
    ("Socializing", "Conversation"),
    (BROAD_SOCIAL, "Social, community and religious activities"),
    ("Television", "Television"),
    ("Leisure", "Culture, leisure, media and sports"),
    ("Cooking", "Cooking"),
    ("Domestic work", "Unpaid domestic work"),
    ("Unpaid caregiving", "Unpaid household caregiving"),
    ("Employment", "Employment and related activities"),
]


def history_rows(surveys):
    history = []
    for activity, label in INDIA_ACTIVITIES:
        cells = [label]
        for wave in ("in98", "in19", "in24"):
            row = surveys.get((wave, activity))
            if row is None:
                cells.append("—")
            else:
                cells.append(
                    " / ".join(
                        f"{Decimal(row[key]):.1f}".removesuffix(".0")
                        for key in ("female_min", "male_min")
                    )
                )
        history.append(cells)
    return history


def country_rows(rows):
    """Format the survey gaps once for the paper and both Markdown tables."""
    activities = (
        "Sleep",
        "Hygiene or grooming",
        "Eating",
        "Socializing",
        "Socializing incl. community and religion",
    )
    for _, group in groupby(rows, key=lambda r: r["source"]):
        by_activity = {r["activity"]: r for r in group}
        sleep = by_activity["Sleep"]
        yield [
            f"{sleep['country']} {sleep['period']}",
            sleep["age"],
            "Participants" if sleep["denominator"] == "participants" else "Everyone",
            *(
                (
                    f"{Decimal(by_activity[a]['gap_min']):+.1f}"
                    if a in by_activity
                    else "—"
                )
                for a in activities
            ),
        ]
