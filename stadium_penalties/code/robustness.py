# Trying to break the Florida result. Each numbered block changes one thing
# and reruns the comparison.
#
#   python code/robustness.py
#
# writes results/robustness.txt
import numpy as np
import pandas as pd
from scipy import stats

from common import RESULTS, SEC, add_measure, load_team_games, sec_visitors

N_BOOT = 4000
rng = np.random.default_rng(7)
out = []


def say(line=""):
    out.append(line)
    print(line)


def fmt_p(p):
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def florida_vs_rest(v, col):
    # one line: Florida's number and rank, the other 15, and both p values
    fla = v.loc[v["stadium"] == "Florida", col]
    rest = v.loc[v["stadium"] != "Florida", col]
    rank = v.groupby("stadium")[col].mean().rank(ascending=False)["Florida"]
    p_own = stats.ttest_1samp(fla, 0).pvalue
    p_other = stats.ttest_ind(fla, rest, equal_var=False).pvalue
    return (f"Florida {fla.mean():+.2f} (rank {int(rank)} of 16, {len(fla)} games), other 15 {rest.mean():+.2f}, "
            f"p vs own average {fmt_p(p_own)}, p vs other 15 {fmt_p(p_other)}")


def cluster_bootstrap(v, col, cluster):
    # 95% interval for Florida minus the other 15. Games in the same season (or by
    # the same visiting team) aren't independent, so resample whole seasons / teams
    # instead of single games
    x = v[col].to_numpy()
    is_fla = (v["stadium"] == "Florida").to_numpy()
    labels = v[cluster].to_numpy()
    groups = [np.where(labels == k)[0] for k in pd.unique(labels)]
    diffs = []
    for _ in range(N_BOOT):
        pick = rng.integers(0, len(groups), len(groups))
        rows = np.concatenate([groups[i] for i in pick])
        if is_fla[rows].sum() < 5:    # a draw with almost no Florida games tells us nothing
            continue
        diffs.append(x[rows][is_fla[rows]].mean() - x[rows][~is_fla[rows]].mean())
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return f"{lo:+.2f} to {hi:+.2f}"


def main():
    games = load_team_games()
    v = sec_visitors(add_measure(games))
    cols = {"four types": "four_above", "delay of game": "delay_of_game_above"}

    say("1. Main measure (box penalties x play-by-play type share)")
    for name, col in cols.items():
        say(f"   {name}: {florida_vs_rest(v, col)}")

    say("\n2. Play-by-play counts as they are, no scaling to the box")
    v_text = sec_visitors(add_measure(games, scale_to_box=False))
    for name, col in cols.items():
        say(f"   {name}: {florida_vs_rest(v_text, col)}")

    say("\n3. Own average from the visitor's other road games only")
    v_road = sec_visitors(add_measure(games, baseline_rows=games["site"] == "away"))
    for name, col in cols.items():
        say(f"   {name}: {florida_vs_rest(v_road, col)}")

    # the text comes from two places, so make sure it isn't just one of them
    say("\n4. By play-by-play source")
    early, late = v[v["season"] <= 2014], v[v["season"] >= 2015]
    for label, d in (("2006-2014 (CFBD text)", early), ("2015-2026 (ESPN text)", late)):
        for name, col in cols.items():
            say(f"   {label}, {name}: {florida_vs_rest(d, col)}")

    say("\n5. Rank test, leave-one-out and outliers (Florida games)")
    fla = v[v["stadium"] == "Florida"]
    rest = v[v["stadium"] != "Florida"]
    for name, col in cols.items():
        by_team = [fla.loc[fla["team"] != t, col].mean() for t in fla["team"].unique()]
        by_season = [fla.loc[fla["season"] != s, col].mean() for s in fla["season"].unique()]
        trimmed = fla[col].sort_values().iloc[:-5].mean()
        say(f"   {name}: Mann-Whitney p {stats.mannwhitneyu(fla[col], rest[col]).pvalue:.4f}; "
            f"leave one visitor out {min(by_team):+.2f} to {max(by_team):+.2f}; "
            f"leave one season out {min(by_season):+.2f} to {max(by_season):+.2f}; "
            f"without the 5 largest games {trimmed:+.2f}")

    say("\n6. Florida minus the other 15, 95% bootstrap interval resampling whole seasons / whole visiting teams")
    for name, col in cols.items():
        say(f"   {name}: seasons {cluster_bootstrap(v, col, 'season')}; visiting teams {cluster_bootstrap(v, col, 'team')}")

    # 7 is the uncomfortable one. If it's the building (the crew, how the play clock
    # gets run) and not the crowd, then the home team should get flagged more there
    # too. So look at the 16 home teams in their own stadiums.
    say("\n7. Home teams in their own stadium (play-by-play counts)")
    g = add_measure(games, scale_to_box=False)
    home = g[(g["site"] == "home") & g["team"].isin(SEC) & g["four_above"].notna()]
    per_game = home.groupby("team")["delay_of_game_game"].mean().sort_values(ascending=False)
    above = home.groupby("team")["delay_of_game_above"].mean().sort_values(ascending=False)
    fla_away = g.loc[(g["team"] == "Florida") & (g["site"] != "home"), "delay_of_game_game"].mean()
    say(f"   delay of game per home game: Florida {per_game['Florida']:.2f} (rank {list(per_game.index).index('Florida') + 1} of 16); "
        f"Florida away from home {fla_away:.2f}")
    say(f"   home team above its own average: Florida {above['Florida']:+.2f}, all 16 home teams {home['delay_of_game_above'].mean():+.2f}")

    # and visitor minus home team inside the same game
    vis = v_text[["game_id", "stadium", "delay_of_game_game"]]
    same = vis.merge(home[["game_id", "delay_of_game_game"]], on="game_id", suffixes=("_visitor", "_home"))
    same["diff"] = same["delay_of_game_game_visitor"] - same["delay_of_game_game_home"]
    by_stadium = same.groupby("stadium")["diff"].mean().sort_values(ascending=False)
    at_fla = same["stadium"] == "Florida"
    p = stats.ttest_ind(same.loc[at_fla, "diff"], same.loc[~at_fla, "diff"], equal_var=False).pvalue
    say(f"   delay of game, visitor minus home team in the same game: Florida {by_stadium['Florida']:+.2f} "
        f"(rank {list(by_stadium.index).index('Florida') + 1} of 16), p vs other 15 {p:.2f}")

    # how much of the box does the text actually catch
    say("\n8. Play-by-play coverage of the box (visiting team-games)")
    v["gap"] = (v["text_flags"] - v["penalties"]).abs()
    cover = v.groupby("stadium")["gap"].apply(lambda s: (s <= 1).mean())
    say(f"   text within one penalty of the box: Florida {cover['Florida']:.0%}, range over the 16 stadiums {cover.min():.0%} to {cover.max():.0%}")

    # are visitors at Florida flagged more in total, or is it the mix? Box score
    # penalties of every kind, above the visitor's own average, same games as item 1
    say("\n9. All penalties (box score total), above the visitor's own average")
    box = games["penalties"].astype(float).where(add_measure(games)["four_game"].notna())
    key = [games["season"], games["team"]]
    total, count = box.groupby(key).transform("sum"), box.groupby(key).transform("count")
    games_box = games.assign(all_above=box - (total - box) / (count - 1).replace(0, np.nan))
    v_box = v.join(games_box["all_above"])
    say(f"   all penalties: {florida_vs_rest(v_box, 'all_above')}")

    (RESULTS / "robustness.txt").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
