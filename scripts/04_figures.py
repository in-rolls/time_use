# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib==3.10.8"]
# ///
"""Draw the survey-weighted distributions from the minute-level histograms."""

import csv
from itertools import accumulate

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from paths import FIGS, TABS  # noqa: E402


def plot():
    with (TABS / "histogram_2024.csv").open() as src:
        rows = list(csv.DictReader(src))
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.1), sharey=True)
    panels = [
        ("sleep", "Sleep, including naps", (4, 14), [4, 6, 8, 10, 12, 14]),
        ("conversation", "Conversation", (0, 6), [0, 1, 2, 3, 4, 5, 6]),
        ("domestic", "Unpaid domestic work", (0, 10), [0, 2, 4, 6, 8, 10]),
    ]
    for ax, (activity, title, limits, ticks) in zip(axes, panels):
        for sex, label, color, line in [
            ("female", "Women and girls", "#16745b", "-"),
            ("male", "Men and boys", "#834182", "--"),
        ]:
            selected = [
                r for r in rows if r["activity"] == activity and r["sex"] == sex
            ]
            hours = [float(r["minutes"]) / 60 for r in selected]
            share = list(accumulate(float(r["weighted_pct"]) for r in selected))
            ax.step(hours, share, where="post", label=label, color=color, ls=line, lw=2)
            if hours[0] == 0:
                ax.scatter(0, share[0], color=color, s=18, clip_on=False)
        ax.set(
            title=title,
            xlim=limits,
            xticks=ticks,
            ylim=(-2, 103),
            xlabel="Hours per day",
        )
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.22)
    axes[0].set_ylabel("Percent reporting this duration or less")
    fig.legend(
        *axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False
    )
    fig.suptitle("Daily time use in India, 2024 · ages 6 and older", fontsize=15)
    fig.tight_layout(rect=(0, 0.10, 1, 0.94))
    fig.savefig(FIGS / "distributions_2024.png", dpi=160)
    fig.savefig(FIGS / "distributions_2024.pdf", metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    plot()
