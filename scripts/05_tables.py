"""Render the paper's tables and prose quantities from the committed estimates."""

import argparse
import csv
from decimal import Decimal

from paths import TABS
from published import country_rows, history_rows

DIARY_ACTIVITIES = [
    ("sleep", "Total sleep and related activities"),
    ("night_sleep", "Night or essential sleep"),
    ("naps", "Incidental sleep and naps"),
    ("conversation", "Conversation"),
    ("domestic", "Unpaid domestic work"),
]


def records(name):
    with (TABS / name).open() as src:
        return list(csv.DictReader(src))


def tex_body(rows):
    return "".join(" & ".join(row) + r" \\" + "\n" for row in rows)


def render():
    published = records("estimates.csv")
    surveys = {(r["source"], r["activity"]): r for r in published}
    history = history_rows(surveys)
    # The paper prints Pakistan's participant denominator in the table note.
    countries = [
        [country, age, *gaps] for country, age, _, *gaps in country_rows(published)
    ]
    diary = {
        (r["sample"], r["activity"], r["sex"]): r
        for r in records("distributions_2024.csv")
    }
    distributions = []
    for activity, label in DIARY_ACTIVITIES:
        for sex, name in (("female", "Female"), ("male", "Male")):
            r = diary["ages_6_plus", activity, sex]
            distributions.append(
                [
                    label if sex == "female" else "",
                    name,
                    *(
                        f"{Decimal(r[key]):.0f}"
                        for key in ("mean", "p10", "median", "p90")
                    ),
                    f"{Decimal(r['zero_pct']):.1f}",
                    r["skewness"],
                ]
            )

    def gap(sample, activity):
        return Decimal(diary[sample, activity, "female"]["mean"]) - Decimal(
            diary[sample, activity, "male"]["mean"]
        )

    (pair,) = records("couples_2024.csv")
    counts = {r["sex"]: int(r["diaries"]) for r in records("diary_counts_2024.csv")}
    macros = {
        "DomesticGap": f"{Decimal(surveys['in24', 'Domestic work']['gap_min']):.0f}",
        "EmploymentGap": f"{-Decimal(surveys['in24', 'Employment']['gap_min']):.0f}",
        "CareGap": f"{Decimal(surveys['in24', 'Unpaid caregiving']['gap_min']):.0f}",
        "Diaries": f"{sum(counts.values()):,}",
        "FemaleDiaries": f"{counts['female']:,}",
        "MaleDiaries": f"{counts['male']:,}",
        "Pairs": f"{int(pair['pairs']):,}",
        "PairSigned": pair["mean_female_minus_male"],
        "PairAbsolute": pair["mean_absolute_gap"],
        "PairEqual": pair["equal_pct"],
        "PairFemale": pair["female_60_plus_more_pct"],
        "PairMale": pair["male_60_plus_more_pct"],
        "SleepGap": f"{gap('ages_6_plus', 'sleep'):.1f}",
        "NightGap": f"{abs(gap('ages_6_plus', 'night_sleep')):.0f}",
        "NapGap": f"{gap('ages_6_plus', 'naps'):.0f}",
        "AdultNightGap": f"{abs(gap('ages_15_to_59', 'night_sleep')):.0f}",
        "AdultNapGap": f"{gap('ages_15_to_59', 'naps'):.0f}",
        "SelfGap": f"{gap('self_report_6_plus', 'sleep'):.0f}",
        "ProxyGap": f"{gap('proxy_report_6_plus', 'sleep'):.0f}",
    }
    commands = "".join(
        "\\newcommand{\\" + name + "}{" + value + "}\n"
        for name, value in macros.items()
    )
    return {
        TABS / "india.tex": tex_body(history),
        TABS / "countries.tex": tex_body(countries),
        TABS / "diaries.tex": tex_body(distributions),
        TABS / "macros.tex": commands,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    for_check = parser.parse_args().check
    for path, body in render().items():
        if for_check:
            if path.read_text() != body:
                raise SystemExit(f"Regenerate {path.name} with make tables")
        else:
            path.write_text(body)
