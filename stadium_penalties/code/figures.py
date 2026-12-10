# the three plain figures in results/figures
#
#   python code/figures.py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import FOUR, LABELS, RESULTS, add_measure, load_team_games, sec_visitors

FIGURES = RESULTS / "figures"
BLUE, ORANGE, GREY, LIGHT = "#0021A5", "#FA4616", "#6b7280", "#c9ccd3"
XLABEL = "Penalties per game above the visiting team's own season average"

plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 14, "axes.titleweight": "bold", "savefig.dpi": 200})


def mark_florida(ax):
    for label in ax.get_yticklabels():
        if label.get_text() == "Florida":
            label.set_color(BLUE)
            label.set_fontweight("bold")


def fig1_total(v):
    s = v.groupby("stadium")["four_above"].mean().sort_values()
    fig, ax = plt.subplots(figsize=(8, 6.5))
    ax.barh(s.index, s.values, color=[BLUE if k == "Florida" else GREY for k in s.index])
    for y, x in enumerate(s.values):
        # max(x, 0) so a negative bar still gets its number to the right of zero
        ax.text(max(x, 0) + 0.01, y, f"{x:+.2f}", va="center")
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlim(s.min() - 0.08, s.max() + 0.1)
    ax.set_xlabel(XLABEL)
    ax.set_title("Visitor false start, delay, motion and substitution penalties\nat SEC stadiums, 2006-2026")
    mark_florida(ax)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig1_four_types_by_stadium.png")
    plt.close(fig)


def fig2_by_type(v):
    t = v.groupby("stadium")[[c + "_above" for c in FOUR]].mean()
    t = t.loc[t.sum(axis=1).sort_values().index]
    fig, ax = plt.subplots(figsize=(9, 6.5))
    # two running edges, because a type that's below zero has to stack leftwards
    pos, neg = np.zeros(len(t)), np.zeros(len(t))
    for c, color in zip(FOUR, [BLUE, ORANGE, GREY, LIGHT]):
        w = t[c + "_above"].to_numpy()
        ax.barh(t.index, w, left=np.where(w >= 0, pos, neg), color=color, edgecolor="white", label=LABELS[c])
        pos += np.clip(w, 0, None)
        neg += np.clip(w, None, 0)
    for y, total in enumerate(t.sum(axis=1)):
        ax.text(pos.max() + 0.12, y, f"{total:+.2f}", va="center", ha="right", fontweight="bold")
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlim(neg.min() - 0.03, pos.max() + 0.14)
    ax.set_xlabel(XLABEL)
    ax.set_title("Visitor pre-snap penalties at SEC stadiums by type, 2006-2026")
    ax.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), fontsize=10)
    mark_florida(ax)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig2_four_types_by_type.png")
    plt.close(fig)


def fig3_night_day(v):
    night = v[v["night"]].groupby("stadium")["four_above"].mean().sort_values()
    day = v[~v["night"]].groupby("stadium")["four_above"].mean().reindex(night.index)
    y = np.arange(len(night))
    fig, ax = plt.subplots(figsize=(8, 6.5))
    ax.hlines(y, day, night, color=LIGHT, lw=2, zorder=1)
    ax.scatter(day, y, color=LIGHT, edgecolor="white", s=70, zorder=2, label="Kickoff before 6 p.m.")
    ax.scatter(night, y, color=[BLUE if k == "Florida" else "black" for k in night.index], s=90, zorder=3,
               label="Kickoff 6 p.m. or later")
    ax.axvline(0, color="black", lw=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(night.index)
    ax.set_xlabel(XLABEL)
    ax.set_title("Visitor pre-snap penalties at SEC stadiums,\nnight and day games, 2006-2026")
    ax.legend(ncol=2, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    mark_florida(ax)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig3_night_and_day.png")
    plt.close(fig)


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    v = sec_visitors(add_measure(load_team_games()))
    fig1_total(v)
    fig2_by_type(v)
    fig3_night_day(v)


if __name__ == "__main__":
    main()
