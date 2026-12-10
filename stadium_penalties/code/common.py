# shared stuff: loading the two data files and building the per-game measure
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"

# the 16 current SEC teams. Texas, Oklahoma, Texas A&M and Missouri count for
# every season, so their home games from before they joined are in here too
SEC = ["Alabama", "Arkansas", "Auburn", "Florida", "Georgia", "Kentucky", "LSU",
       "Mississippi State", "Missouri", "Oklahoma", "Ole Miss", "South Carolina",
       "Tennessee", "Texas", "Texas A&M", "Vanderbilt"]

# category in the flags file -> column name
TYPES = {
    "False start": "false_start",
    "Delay of game": "delay_of_game",
    "Illegal formation / motion": "formation_motion",
    "Too many men / substitution": "substitution",
}
FOUR = list(TYPES.values())
LABELS = {"false_start": "False start", "delay_of_game": "Delay of game",
          "formation_motion": "Formation or motion", "substitution": "Substitution",
          "four": "All four types"}

NIGHT_HOUR = 18   # night game = kickoff at 6 p.m. or later on the stadium's clock


def load_team_games():
    games = pd.read_csv(DATA / "team_games.csv")
    flags = pd.read_csv(DATA / "penalty_flags.csv.gz", usecols=["game_id", "team", "category"])

    # count the flags of each type for every team-game
    flags["type"] = flags["category"].map(TYPES).fillna("other")
    counts = flags.groupby(["game_id", "team", "type"]).size().unstack(fill_value=0)
    counts["text_flags"] = counts.sum(axis=1)    # all flags found in the text, any type
    counts = counts[FOUR + ["text_flags"]].reset_index()

    n = len(games)
    games = games.merge(counts, on=["game_id", "team"], how="left")
    assert len(games) == n
    games[FOUR + ["text_flags"]] = games[FOUR + ["text_flags"]].fillna(0)
    games["night"] = games["kickoff_hour_local"] >= NIGHT_HOUR
    return games


def add_measure(games, scale_to_box=True, baseline_rows=None):
    # Adds three columns per penalty type: <type>_game, <type>_own, <type>_above.
    #
    # _game is the estimate for that game. The box score knows how many penalties
    # there were but not what they were. The play-by-play knows what they were but
    # misses a few. So: box penalties x the type's share of the flags found in the
    # text. scale_to_box=False skips that and just uses the text count.
    #
    # _own is what the same team averaged in its other games that season, with this
    # game left out. baseline_rows narrows which games can go into that average
    # (robustness.py uses it for road games only).
    #
    # _above = _game - _own
    #
    # A game with 0 penalties in the box score is a measured zero, not missing
    # play-by-play, so it counts (as 0 of every type). A game with box penalties
    # but no flags in the text is missing play-by-play and stays out.
    g = games.copy()
    has_text = g["text_flags"] > 0
    zero_box = g["penalties"] == 0
    usable = has_text | zero_box
    in_base = usable if baseline_rows is None else usable & baseline_rows
    key = [g["season"], g["team"]]

    for c in FOUR:
        if scale_to_box:
            est = g[c] / g["text_flags"].where(has_text) * g["penalties"]
        else:
            est = g[c].astype(float)
        est = est.mask(zero_box & ~has_text, 0.0).where(usable)
        base = est.where(in_base)
        total = base.groupby(key).transform("sum")
        count = base.groupby(key).transform("count")
        own = (total - base.fillna(0)) / (count - base.notna()).replace(0, np.nan)
        g[c + "_game"] = est
        g[c + "_own"] = own
        g[c + "_above"] = est - own

    for suffix in ("_game", "_own", "_above"):
        g["four" + suffix] = g[[c + suffix for c in FOUR]].sum(axis=1, skipna=False)
    return g


def sec_visitors(g):
    # true road games at the 16 stadiums (neutral sites are out), and only the
    # ones where the measure exists
    v = g[(g["site"] == "away") & g["opponent"].isin(SEC) & g["four_above"].notna()].copy()
    return v.rename(columns={"opponent": "stadium"})
