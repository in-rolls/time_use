"""Convert published female and male survey means to daily minute gaps."""

import argparse
import csv
import io
from decimal import Decimal
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MINUTES = Decimal(60)


def read_rows(filename):
    with (ROOT / "data" / filename).open(encoding="utf-8", newline="") as src:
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


def outputs():
    rows = estimates()
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    lines = [
        "# Time use by survey",
        "",
        "The gap is the female mean minus the male mean in daily minutes. "
        "The calculation uses the source values before rounding.",
        "",
    ]
    activities = (
        "Sleep",
        "Hygiene or grooming",
        "Eating",
        "Socializing",
        "Socializing incl. community and religion",
    )
    comparison = [
        "| Survey | Ages | Average over | Sleep | Hygiene or grooming | Eating "
        "| Socializing | Socializing incl. community and religion |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for _, group in groupby(rows, key=lambda r: r["source"]):
        by_activity = {r["activity"]: r for r in group}
        sleep = by_activity["Sleep"]
        cells = [
            f"{sleep['country']} {sleep['period']}",
            sleep["age"],
            "Participants" if sleep["denominator"] == "participants" else "Everyone",
            *(
                f"{by_activity[a]['gap_min']:+.1f}" if a in by_activity else "—"
                for a in activities
            ),
        ]
        comparison.append("| " + " | ".join(cells) + " |")
    lines.extend(comparison)
    lines.extend(
        [
            "",
            "India's first round covered six states. UK personal care includes "
            "unspecified personal care. Pakistan's detailed means cover only "
            "people who recorded the activity. Dashes indicate an unavailable "
            "comparison in the extracted tables. See each survey's labels below.",
            "",
        ]
    )
    for _, group in groupby(rows, key=lambda r: r["source"]):
        group = list(group)
        first = group[0]
        lines.extend(
            [
                f"## {first['country']}, {first['period']}",
                "",
                f"{first['coverage']}, ages {first['age']}. "
                f"[Published estimates]({first['url']})",
                "",
                "| Activity as published | Table or code | Average over "
                "| Female | Male | Gap |",
                "|---|---|---|---:|---:|---:|",
            ]
        )
        for row in group:
            writer.writerow(
                {k: f"{v:.2f}" if isinstance(v, Decimal) else v for k, v in row.items()}
            )
            lines.append(
                f"| {row['source_label']} | {row['table']} | {row['denominator']} "
                f"| {row['female_min']:.1f} | {row['male_min']:.1f} "
                f"| {row['gap_min']:+.1f} |"
            )
        lines.append("")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    begin = "<!-- BEGIN survey comparison -->"
    end = "<!-- END survey comparison -->"
    before, existing = readme.split(begin)
    _, after = existing.split(end)
    return {
        "estimates.csv": buf.getvalue(),
        "results.md": "\n".join(lines),
        "README.md": before + "\n".join([begin, "", *comparison, "", end]) + after,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check the committed results against the source cells",
    )
    args = parser.parse_args()
    for name, content in outputs().items():
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {name} with python3 analyze.py")
        else:
            path.write_text(content, encoding="utf-8")
