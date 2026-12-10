# the charts in charts/ that come from the per-game measure: the plain per-game
# chart (04d), the above-own-average charts (14e, 14f, 15b-24b, 30-44) and the
# rank grid (50). Built from the same numbers as results/tables.
#
#   python code/charts.py
import itertools

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from common import FOUR, ROOT, add_measure, load_team_games, sec_visitors

CHARTS = ROOT / "charts"
BLUE, ORANGE, GREY, LIGHT = "#0021A5", "#FA4616", "#6b7280", "#c9ccd3"
INK, SUB, GRID = "#1a1a1f", "#3a3a40", "#e6e6e6"
TYPE_COLOR = dict(zip(FOUR, [BLUE, ORANGE, GREY, LIGHT]))
LEGEND = {"false_start": "False start", "delay_of_game": "Delay of game",
          "formation_motion": "Formation or motion", "substitution": "Substitution"}
WORD = {"false_start": "false start", "delay_of_game": "delay", "formation_motion": "motion",
        "substitution": "substitution"}
SLUG = {"false_start": "false_start", "delay_of_game": "delay", "formation_motion": "motion",
        "substitution": "substitution"}
ABBR = {"false_start": "FS", "delay_of_game": "D", "formation_motion": "M", "substitution": "S"}
SUBTITLE = "At SEC stadiums, above the team's own season average, 2006-2026"
XLABEL = "Flags per game above the visitor's own average"
COMBOS = [c for k in (1, 2, 3, 4) for c in itertools.combinations(FOUR, k)]

plt.rcParams.update({"font.family": "Lato", "font.size": 15, "text.color": INK,
                     "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB,
                     "savefig.dpi": 150})


def title_for(combo):
    words = [WORD[c] for c in combo]
    joined = words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]
    return f"Visitor {joined} flags"


def slug_for(combo):
    return "_".join(SLUG[c] for c in combo)


def footer(fig, y, size):
    # data source on the left, "Gator Analytics | @gatadata88" on the right
    fig.add_artist(plt.Line2D([0.04, 0.96], [y + 0.027, y + 0.027], color="#d0d0d0", lw=0.8))
    fig.text(0.04, y, "Data: CollegeFootballData.com and ESPN play-by-play", fontsize=size - 4, color="#6b7280",
             va="center")
    handle = fig.text(0.96, y, "@gatadata88", fontsize=size, fontweight="bold", color=ORANGE, ha="right",
                      va="center")
    width = handle.get_window_extent(fig.canvas.get_renderer()).width / fig.bbox.width
    fig.text(0.96 - width - 0.004, y, "Gator Analytics  |", fontsize=size, fontweight="bold", color=BLUE,
             ha="right", va="center")


def frame(fig, ax, title, subtitle, wrap_title=False):
    # title, subtitle and footer in the house style
    fig.text(0.5, 0.975, title, ha="center", va="top", fontsize=27, fontweight="bold", color=INK,
             wrap=wrap_title)
    fig.text(0.5, 0.905 if "\n" in title else 0.925, subtitle, ha="center", va="top", fontsize=17, color=SUB)
    footer(fig, 0.025, 16)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#d0d0d0")
    ax.tick_params(length=0)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def mark_florida(ax):
    for label in ax.get_yticklabels():
        if label.get_text() == "Florida":
            label.set_color(BLUE)
            label.set_fontweight("bold")


def two_line(title):
    # break a long title into two lines at the word nearest the middle
    if len(title) <= 40:
        return title
    words = title.split()
    cut = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(title) / 2))
    return " ".join(words[:cut]) + "\n" + " ".join(words[cut:])


def bar_chart(s, title, subtitle, xlabel, fmt, path, signed_axis):
    s = s.sort_values()
    fig = plt.figure(figsize=(13, 14))
    ax = fig.add_axes([0.24, 0.135, 0.72, 0.69])
    colors = [BLUE if k == "Florida" else GREY for k in s.index]
    ax.barh(s.index, s.values, color=colors, height=0.64)
    span = s.max() - min(s.min(), 0)
    for y, (k, x) in enumerate(s.items()):
        ha, off = ("left", 0.012 * span) if x >= 0 else ("right", -0.012 * span)
        ax.text(x + off, y, fmt(x), va="center", ha=ha, fontsize=19, fontweight="bold",
                color=BLUE if k == "Florida" else SUB)
    if signed_axis:
        ax.axvline(0, color="black", lw=1)
        ax.set_xlim(min(s.min(), 0) - 0.2 * span, s.max() + 0.14 * span)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%.1f"))
    else:
        ax.set_xlim(0, s.max() * 1.13)
    ax.set_ylim(-0.6, len(s) - 0.4)
    ax.tick_params(axis="y", labelsize=19, pad=8)
    ax.tick_params(axis="x", labelsize=17)
    ax.set_xlabel(xlabel, fontsize=20, labelpad=10)
    frame(fig, ax, two_line(title), subtitle)
    mark_florida(ax)
    fig.savefig(path)
    plt.close(fig)


def stacked_chart(v, combo, path):
    t = v.groupby("stadium")[[c + "_above" for c in combo]].mean()
    t = t.loc[t.sum(axis=1).sort_values().index]
    total = t.sum(axis=1)
    fig = plt.figure(figsize=(13, 14))
    ax = fig.add_axes([0.2, 0.135, 0.68, 0.67 if len(combo) > 2 else 0.7])
    pos, neg = np.zeros(len(t)), np.zeros(len(t))
    for c in combo:
        w = t[c + "_above"].to_numpy()
        left = np.where(w >= 0, pos, neg)
        ax.barh(t.index, w, left=left, color=TYPE_COLOR[c], edgecolor="white", lw=1.5, height=0.64)
        for y, (lft, width) in enumerate(zip(left, w)):
            if abs(width) >= 0.065:
                ax.text(lft + width / 2, y, f"{width:+.2f}", ha="center", va="center", fontsize=14,
                        fontweight="bold", color=INK if c == "substitution" else "white")
        pos += np.clip(w, 0, None)
        neg += np.clip(w, None, 0)
    ax.axvline(0, color="black", lw=1)
    lo, hi = min(neg.min(), 0), pos.max()
    ax.set_xlim(lo - 0.03 * (hi - lo), hi + 0.04 * (hi - lo))
    ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%.1f"))
    ax.set_ylim(-0.6, len(t) - 0.4)
    for y, (k, x) in enumerate(total.items()):
        ax.text(1.115, y, f"{x:+.2f}" if round(x, 2) != 0 else "0.00", transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontsize=21, fontweight="bold", color=BLUE if k == "Florida" else INK)
    ax.text(1.115, len(t) - 0.3, "Total", transform=ax.get_yaxis_transform(), ha="right", va="bottom",
            fontsize=15, color=SUB)
    ax.legend(handles=[Patch(color=TYPE_COLOR[c], label=LEGEND[c]) for c in combo], ncol=len(combo),
              frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.035), fontsize=17, handlelength=1.2)
    ax.tick_params(axis="y", labelsize=19, pad=8)
    ax.tick_params(axis="x", labelsize=17)
    ax.set_xlabel(XLABEL, fontsize=20, labelpad=10)
    frame(fig, ax, two_line(title_for(combo)), SUBTITLE)
    mark_florida(ax)
    fig.savefig(path)
    plt.close(fig)


def night_day_chart(v, combo, path):
    x = v[[c + "_above" for c in combo]].sum(axis=1)
    night = x[v["night"]].groupby(v.loc[v["night"], "stadium"]).mean().sort_values()
    day = x[~v["night"]].groupby(v.loc[~v["night"], "stadium"]).mean().reindex(night.index)
    y = np.arange(len(night))
    fig = plt.figure(figsize=(13, 14.5))
    ax = fig.add_axes([0.24, 0.135, 0.72, 0.68])
    fla = list(night.index).index("Florida")
    ax.axhspan(fla - 0.45, fla + 0.45, color="#dde2f3", zorder=0)
    ax.hlines(y, day, night, color=LIGHT, lw=3, zorder=1)
    big = np.array([k == "Florida" for k in night.index])
    ax.scatter(day, y, color=LIGHT, edgecolor="white", s=np.where(big, 450, 180), lw=1.5, zorder=2)
    ax.scatter(night, y, color=INK, s=np.where(big, 650, 380), zorder=3)
    lo, hi = min(night.min(), day.min(), 0), max(night.max(), day.max())
    pad = 0.02 * (hi - lo)
    for i, (k, n) in enumerate(night.items()):
        right = n >= day[k]
        label = f"{n:+.2f}" if round(n, 2) != 0 else "0.00"
        ax.text(n + (pad * 1.4 if right else -pad * 1.4), i, label, ha="left" if right else "right",
                va="center", fontsize=17, fontweight="bold", color=INK, zorder=4)
    ax.axvline(0, color="black", lw=1, zorder=1)
    ax.set_xlim(lo - 0.12 * (hi - lo), hi + 0.12 * (hi - lo))
    ax.set_ylim(-0.6, len(night) - 0.4)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%.1f"))
    ax.set_yticks(y)
    ax.set_yticklabels(night.index)
    ax.legend(handles=[plt.Line2D([], [], ls="", marker="o", ms=18, color=INK, label="Kickoff 6 p.m. or later"),
                       plt.Line2D([], [], ls="", marker="o", ms=12, color=LIGHT, label="Kickoff before 6 p.m.")],
              ncol=2, frameon=False, loc="lower center", bbox_to_anchor=(0.6, 1.035), fontsize=17,
              columnspacing=3)
    ax.tick_params(axis="y", labelsize=19, pad=8)
    ax.tick_params(axis="x", labelsize=17)
    ax.set_xlabel(XLABEL, fontsize=20, labelpad=10)
    frame(fig, ax, two_line(title_for(combo)), SUBTITLE)
    mark_florida(ax)
    fig.savefig(path)
    plt.close(fig)


def rank_grid(v, path):
    cols = {}
    for combo in COMBOS:
        x = v[[c + "_above" for c in combo]].sum(axis=1)
        cols[combo] = x.groupby(v["stadium"]).mean().rank(ascending=False, method="min")
    r = pd.DataFrame(cols)
    avg = r.mean(axis=1)
    r = r.loc[avg.sort_values(kind="stable").index]
    fig = plt.figure(figsize=(17, 16))
    ax = fig.add_axes([0.22, 0.17, 0.755, 0.64])
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("ranks", ["#6f86d6", "#ffffff"])
    for i, (stadium, row) in enumerate(r.iterrows()):
        for j, rank in enumerate(row):
            ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor=cmap((rank - 1) / 15), edgecolor="white", lw=3))
            ax.text(j + 0.5, i + 0.5, f"{int(rank)}", ha="center", va="center", fontsize=19, color=INK)
    ax.set_xlim(0, len(COMBOS))
    ax.set_ylim(len(r), 0)
    ax.axis("off")
    for i, stadium in enumerate(r.index):
        fla = stadium == "Florida"
        ax.text(-1.1, i + 0.5, stadium, ha="right", va="center", fontsize=20,
                color=BLUE if fla else SUB, fontweight="bold" if fla else "normal")
        ax.text(-0.55, i + 0.5, f"{avg[stadium]:.1f}", ha="center", va="center", fontsize=21, fontweight="bold",
                color=BLUE if fla else INK)
    ax.text(-0.55, -0.15, "Average\nrank", ha="center", va="bottom", fontsize=17, color=SUB, linespacing=0.95)
    for j, combo in enumerate(COMBOS):
        label = "All\nfour" if len(combo) == 4 else "\n".join(ABBR[c] for c in combo)
        ax.text(j + 0.5, -0.15, label, ha="center", va="bottom", fontsize=17, color=SUB, linespacing=0.95)
    fig.text(0.5, 0.135, "FS = false start     D = delay of game     M = formation or motion     S = substitution",
             ha="center", fontsize=21, color=SUB)
    fig.legend(handles=[Patch(facecolor="#6f86d6", label="1 = most visitor flags"),
                        Patch(facecolor="white", edgecolor="#d0d0d0", label="16 = fewest")],
               ncol=2, frameon=False, loc="center", bbox_to_anchor=(0.5, 0.09), fontsize=19, columnspacing=4)
    fig.text(0.5, 0.975, "Visitor flag ranks by stadium and flag type", ha="center", va="top", fontsize=30,
             fontweight="bold")
    fig.text(0.5, 0.935, "Rank of 16 SEC stadiums, flags above the visitor's own average, 2006-2026",
             ha="center", va="top", fontsize=19, color=SUB)
    footer(fig, 0.025, 18)
    fig.savefig(path)
    plt.close(fig)


def main():
    v = sec_visitors(add_measure(load_team_games()))
    four = tuple(FOUR)

    bar_chart(v.groupby("stadium")["four_game"].mean(), title_for(four),
              "Per game at SEC stadiums, 2006-2026", "Visiting team flags per game (the four types)",
              lambda x: f"{x:.2f}", CHARTS / "04d_visitor_false_start_delay_motion_substitution.png", False)
    bar_chart(v.groupby("stadium")["four_above"].mean(), title_for(four), SUBTITLE, XLABEL,
              lambda x: f"{x:+.2f}",
              CHARTS / "14e_visitor_false_start_delay_motion_substitution_above_own_average.png", True)
    stacked_chart(v, four, CHARTS / "14f_visitor_false_start_delay_motion_substitution_by_type_above_own_average.png")

    multi = [c for c in COMBOS if 2 <= len(c) <= 3]
    for n, combo in enumerate(multi, start=15):
        stacked_chart(v, combo, CHARTS / f"{n}b_visitor_{slug_for(combo)}_by_type_above_own_average.png")
    for n, combo in enumerate(COMBOS, start=30):
        night_day_chart(v, combo, CHARTS / f"{n}_visitor_{slug_for(combo)}_night_and_day_above_own_average.png")

    rank_grid(v, CHARTS / "50_stadium_ranks_by_flag_combination.png")


if __name__ == "__main__":
    main()
