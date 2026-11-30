"""Build the source-by-source estimates and reader tables."""

import argparse
import csv
import io
from decimal import Decimal
from itertools import groupby

from paths import ROOT
from published import country_rows, estimates, history_rows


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
    comparison = [
        "| Survey | Ages | Average over | Sleep | Hygiene or grooming | Eating "
        "| Socializing | Socializing incl. community and religion |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    comparison.extend("| " + " | ".join(cells) + " |" for cells in country_rows(rows))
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
    readme = before + "\n".join([begin, "", *comparison, "", end]) + after
    history = history_rows({(row["source"], row["activity"]): row for row in rows})
    md = [
        "| Activity (female / male minutes) | 1998–99, six states | "
        "2019, India | 2024, India |",
        "|---|---:|---:|---:|",
        *("| " + " | ".join(row) + " |" for row in history),
    ]
    begin, end = "<!-- BEGIN Indian surveys -->", "<!-- END Indian surveys -->"
    before, rest = readme.split(begin)
    _, after = rest.split(end)
    return {
        "tabs/estimates.csv": buf.getvalue(),
        "notes/results.md": "\n".join(lines),
        "README.md": before + "\n".join([begin, "", *md, "", end]) + after,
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
                raise SystemExit(f"Regenerate {name} with make published")
        else:
            path.write_text(content, encoding="utf-8")
