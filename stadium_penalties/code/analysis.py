# The main numbers. Visiting team pre-snap penalties at SEC stadiums, 2006-2026.
#
#   python code/analysis.py
#
# writes results/tables/*.csv and results/summary.txt
import itertools

import numpy as np
import pandas as pd
from scipy import stats

from common import FOUR, LABELS, RESULTS, add_measure, load_team_games, sec_visitors

TABLES = RESULTS / "tables"
MEASURES = ["four"] + FOUR
N_PERM = 10_000
rng = np.random.default_rng(2026)


def holm(p):
    # Holm adjustment: p values corrected for running several tests at once
    p = np.asarray(p, dtype=float)
    order = np.argsort(p)
    adj = np.maximum.accumulate((len(p) - np.arange(len(p))) * p[order]).clip(max=1)
    out = np.empty_like(adj)
    out[order] = adj
    return out


def p_sign_flip(x):
    # is the mean of x different from zero? flip the signs at random and see
    # how often the mean lands as far out as the real one
    flips = rng.choice([-1.0, 1.0], size=(N_PERM, len(x)))
    sims = (flips * x).mean(axis=1)
    return (1 + np.sum(np.abs(sims) >= abs(x.mean()))) / (N_PERM + 1)


def p_label_shuffle(a, b):
    # same idea for two groups: shuffle which games count as group a
    both = np.concatenate([a, b])
    observed = abs(a.mean() - b.mean())
    hits = 0
    for _ in range(N_PERM):
        s = rng.permutation(both)
        hits += abs(s[:len(a)].mean() - s[len(a):].mean()) >= observed
    return (1 + hits) / (N_PERM + 1)


def stadium_table(v):
    rows = []
    for stadium, d in v.groupby("stadium"):
        row = {"stadium": stadium, "games": len(d),
               "four_at_stadium": d["four_game"].mean(), "four_own_average": d["four_own"].mean()}
        for m in MEASURES:
            row[m + "_above"] = d[m + "_above"].mean()
            row[m + "_se"] = d[m + "_above"].sem()
        rows.append(row)
    return pd.DataFrame(rows).sort_values("four_above", ascending=False)


def florida_tests(v):
    # Florida against zero (the visitors' own average) and against the other 15
    # stadiums, for all games and then night and day separately
    subsets = {"all games": v, "6 p.m. or later": v[v["night"]], "before 6 p.m.": v[~v["night"]]}
    rows = []
    for m in MEASURES:
        for name, d in subsets.items():
            fla = d.loc[d["stadium"] == "Florida", m + "_above"].to_numpy()
            rest = d.loc[d["stadium"] != "Florida", m + "_above"].to_numpy()
            rows.append({
                "measure": LABELS[m], "games": name,
                "n_florida": len(fla), "n_other": len(rest),
                "florida": fla.mean(), "other_15": rest.mean(),
                "p_vs_own_average": stats.ttest_1samp(fla, 0).pvalue,
                "p_vs_other_15": stats.ttest_ind(fla, rest, equal_var=False).pvalue,
                "p_vs_own_average_perm": p_sign_flip(fla),
                "p_vs_other_15_perm": p_label_shuffle(fla, rest),
            })
    return pd.DataFrame(rows)


def florida_vs_each(v, m="four"):
    fla = v.loc[v["stadium"] == "Florida", m + "_above"].to_numpy()
    rows = []
    for stadium, d in v[v["stadium"] != "Florida"].groupby("stadium"):
        x = d[m + "_above"].to_numpy()
        rows.append({"stadium": stadium, "games": len(x), "above": x.mean(),
                     "florida_minus": fla.mean() - x.mean(),
                     "p_welch": stats.ttest_ind(fla, x, equal_var=False).pvalue,
                     "p_perm": p_label_shuffle(fla, x)})
    t = pd.DataFrame(rows)
    t["p_welch_holm"] = holm(t["p_welch"])    # corrected for the 15 one-on-one comparisons
    return t.sort_values("above", ascending=False)


def leader_test(v, m, n_perm=5000):
    # Nobody picked Florida ahead of time. It's just the biggest of 16 numbers, and
    # the biggest of 16 numbers always looks impressive. So the fair question is how
    # often the top stadium gets this high when the stadium labels are shuffled
    # (within season, so every stadium keeps its number of games each year).
    x = v[m + "_above"].to_numpy()
    codes, names = pd.factorize(v["stadium"])
    seasons = v["season"].to_numpy()
    season_rows = [np.where(seasons == s)[0] for s in np.unique(seasons)]

    def means(c):
        return np.bincount(c, weights=x, minlength=len(names)) / np.bincount(c, minlength=len(names))

    real = means(codes)
    hits = 0
    for _ in range(n_perm):
        c = codes.copy()
        for rows in season_rows:
            c[rows] = rng.permutation(codes[rows])
        hits += means(c).max() >= real.max()
    return names[real.argmax()], real.max(), (1 + hits) / (n_perm + 1)


def combination_table(v):
    # Florida for every combination of the four types: 4 singles, 6 pairs, 4 trios
    # and all four. Shows whether the result depends on which types you lump together.
    # t tests only, no permutations
    subsets = {"all games": v, "6 p.m. or later": v[v["night"]], "before 6 p.m.": v[~v["night"]]}
    rows = []
    for size in (1, 2, 3, 4):
        for combo in itertools.combinations(FOUR, size):
            for name, d in subsets.items():
                x = d[[c + "_above" for c in combo]].sum(axis=1)
                by_stadium = x.groupby(d["stadium"]).mean()
                fla, rest = x[d["stadium"] == "Florida"], x[d["stadium"] != "Florida"]
                rows.append({
                    "types": " + ".join(LABELS[c] for c in combo), "games": name, "n_florida": len(fla),
                    "florida": fla.mean(),
                    "florida_rank": int(by_stadium.rank(ascending=False, method="min")["Florida"]),
                    "leader": by_stadium.idxmax(), "other_15": rest.mean(),
                    "p_vs_own_average": stats.ttest_1samp(fla, 0).pvalue,
                    "p_vs_other_15": stats.ttest_ind(fla, rest, equal_var=False).pvalue,
                })
    t = pd.DataFrame(rows)
    # Florida vs the other 15, corrected for testing many combinations: across the
    # 15 combinations (all games), and across all 45 combination x time-of-day cells
    all_games = t["games"] == "all games"
    t.loc[all_games, "p_vs_other_15_holm_15"] = holm(t.loc[all_games, "p_vs_other_15"])
    t["p_vs_other_15_holm_45"] = holm(t["p_vs_other_15"])
    return t


def leader_test_all_combinations(v, n_perm=5000):
    # The leader test corrects for picking the top stadium, but not for picking the
    # measure. This does both: shuffle the stadium labels within season, find the
    # top stadium for each of the 15 combinations (all games), and compare each real
    # leader p with the smallest p across the 15 in every shuffle (min-p method)
    combos = [c for k in (1, 2, 3, 4) for c in itertools.combinations(FOUR, k)]
    xs = np.column_stack([v[[c + "_above" for c in combo]].sum(axis=1) for combo in combos])
    codes, names = pd.factorize(v["stadium"])
    seasons = v["season"].to_numpy()
    season_rows = [np.where(seasons == s)[0] for s in np.unique(seasons)]
    n = np.bincount(codes, minlength=len(names))

    def top(c):
        # the top stadium's mean for each combination
        return np.array([(np.bincount(c, weights=xs[:, j], minlength=len(names)) / n).max()
                         for j in range(xs.shape[1])])

    real = top(codes)
    sims = np.empty((n_perm, len(combos)))
    for i in range(n_perm):
        c = codes.copy()
        for rows in season_rows:
            c[rows] = rng.permutation(codes[rows])
        sims[i] = top(c)
    p_real = (1 + (sims >= real).sum(axis=0)) / (n_perm + 1)
    # each shuffle's own p values, then the smallest of the 15
    # (for each shuffle and combination: how many shuffles reach at least that high)
    at_least = np.column_stack([n_perm - np.searchsorted(np.sort(sims[:, j]), sims[:, j], side="left")
                                for j in range(len(combos))])
    min_p = (at_least / n_perm).min(axis=1)
    p_adj = np.array([(1 + (min_p <= p).sum()) / (n_perm + 1) for p in p_real])
    leaders = [names[(np.bincount(codes, weights=xs[:, j], minlength=len(names)) / n).argmax()]
               for j in range(len(combos))]
    return pd.DataFrame({"types": [" + ".join(LABELS[c] for c in combo) for combo in combos],
                         "leader": leaders, "leader_value": real, "p_leader": p_real, "p_leader_adjusted": p_adj})


def main():
    TABLES.mkdir(parents=True, exist_ok=True)
    g = add_measure(load_team_games())
    v = sec_visitors(g)
    road = g[(g["site"] == "away") & g["four_above"].notna()]    # every FBS road game, for context

    t1 = stadium_table(v)
    t2 = florida_tests(v)
    t3 = florida_vs_each(v)
    t1.round(3).to_csv(TABLES / "table1_stadiums.csv", index=False)
    t2.round(4).to_csv(TABLES / "table2_florida_tests.csv", index=False)
    t3.round(4).to_csv(TABLES / "table3_florida_vs_each_stadium.csv", index=False)

    per_stadium = v.groupby("stadium").size()
    lines = [
        "Visiting-team pre-snap penalties at SEC stadiums, 2006-2026",
        f"Visiting team-games: {len(v):,} ({per_stadium.min()} to {per_stadium.max()} per stadium), "
        f"{int(v['night'].sum())} at 6 p.m. or later",
        f"All FBS road games, four types above own average: {road['four_above'].mean():+.3f} ({len(road):,} team-games)",
        "",
        "Table 1. Four types per game above the visitor's own season average",
        t1[["stadium", "games", "four_at_stadium", "four_own_average", "four_above", "four_se"]].round(2).to_string(index=False),
        "",
        "Table 2. Florida: t tests (permutation p values are in the csv)",
        t2[["measure", "games", "n_florida", "florida", "other_15", "p_vs_own_average", "p_vs_other_15"]].round(4).to_string(index=False),
        "",
        "Table 3. Florida against each other stadium, four types",
        t3.round(3).to_string(index=False),
        "",
        "Leader test (stadium labels shuffled within season)",
    ]
    for m in ("four", "delay_of_game", "false_start"):
        name, value, p = leader_test(v, m)
        lines.append(f"  {LABELS[m]}: leader {name} {value:+.3f}, chance of a leader that high p = {p:.4f}")

    # this goes last on purpose. it doesn't use the random numbers, but keeping it
    # at the end means nothing above can shift if it ever does
    t4 = combination_table(v)
    t4.round(4).to_csv(TABLES / "table4_florida_combinations.csv", index=False)
    lines += ["", "Table 4. Florida for every combination of the four types (rank of 16 stadiums)",
              t4.round(4).to_string(index=False)]

    # multiple comparisons. Also last, so the random numbers above don't move
    t5 = leader_test_all_combinations(v)
    t5.round(4).to_csv(TABLES / "table5_leader_test_adjusted.csv", index=False)
    four = t4[(t4["types"].str.count(r"\+") == 3) & (t4["games"] == "all games")].iloc[0]
    delay = t4[(t4["types"] == "Delay of game") & (t4["games"] == "all games")].iloc[0]
    lines += ["", "Adjusted for multiple comparisons (Holm)",
              f"  Florida vs other 15, all four types: p {four['p_vs_other_15']:.4f}, adjusted over the 15 combinations "
              f"{four['p_vs_other_15_holm_15']:.4f}, over all 45 cells {four['p_vs_other_15_holm_45']:.4f}",
              f"  Florida vs other 15, delay of game: p {delay['p_vs_other_15']:.4f}, adjusted over the 15 combinations "
              f"{delay['p_vs_other_15_holm_15']:.4f}, over all 45 cells {delay['p_vs_other_15_holm_45']:.4f}",
              "  Florida vs each other stadium, four types, adjusted over the 15 stadiums: see p_welch_holm in Table 3",
              "",
              "Table 5. Leader test for each combination (all games), adjusted for the 15 combinations (min-p)",
              t5.round(4).to_string(index=False)]

    text = "\n".join(lines)
    (RESULTS / "summary.txt").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
