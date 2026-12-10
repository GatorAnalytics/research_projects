# Visiting team pre-snap penalties at SEC stadiums, 2006-2026

Do visiting teams commit more pre-snap penalties in some SEC stadiums than in others, and is Florida one of
them? This folder has the code, the results and the write-up.

**The write-up, with the charts, is in [ANALYSIS.md](ANALYSIS.md).** Start there if you came from the post.

"Pre-snap penalties" means four types together: false start, delay of game, illegal formation / shift /
motion, and too many men / illegal substitution.

## The result in one screen

Visiting teams at Florida commit 0.82 more of these a game than the same teams average in their other games
that season (2.86 against 2.04, 117 games). That is the largest figure of the 16 stadiums. The other 15
average +0.35.

| Comparison | Result | Adjusted for the 15 ways of counting |
|---|---|---|
| Florida vs. the visitors' own average | +0.82, p < 0.001 | |
| Florida vs. the other 15 stadiums together | +0.82 against +0.35, p = 0.005 | p = 0.05 |
| Chance that the top stadium of 16 is this high by luck | p = 0.04 | p = 0.25 |
| Florida vs. Tennessee (2nd, +0.60) | p = 0.33 | |

The adjusted column allows for the fact that the four types together is one of 15 ways of adding up the four
types (each alone, the pairs, the trios and all four). Florida vs. the other 15 is Holm-adjusted; the
top-stadium test is adjusted with the same shuffles across all 15.

So Florida is first and above the group as a whole, though after the adjustment that is borderline (p =
0.05). It can't be told apart from the next six stadiums one at a time (Tennessee, Georgia, Missouri, Texas,
Oklahoma, Auburn). Most of the gap is delay of game: +0.40 at Florida against +0.13 elsewhere, p = 0.002
(0.03 adjusted), and the chance that the top stadium on delay of game is this high by luck is 0.004 adjusted.
Florida is 1st of 16 in every combination of the four types that includes delay of game and in none that
leave it out.

Visitors at Florida aren't flagged more in total. Counting every penalty in the box score, they are +0.30
above their own average, 5th of 16, against +0.16 at the other 15 (p = 0.62). What is different at Florida
is the share of their flags that are pre-snap.

This is not evidence about crowd noise specifically. The end of the methodology section in the write-up
explains why.

## What's in here

```
ANALYSIS.md               the write-up
charts/                   charts used in the write-up, plus the rest of the set
data/                     not in the repo, see below
code/
  common.py               loading, and the per-game measure
  analysis.py             tables 1-4 and the leader test
  robustness.py           the checks
  figures.py              three plain figures
  charts.py               the charts in charts/ that use the per-game measure
results/
  summary.txt, robustness.txt, tables/, figures/
```

## Running it

The two data files are not in this repo. If you want to reproduce this, email me and I'll send them. They go
in a `data/` folder next to `code/`.

Python 3.10 or newer.

```
pip install -r requirements.txt
python code/analysis.py
python code/robustness.py
python code/figures.py
python code/charts.py
```

The first three rebuild everything in `results/`, and `charts.py` rebuilds the charts in `charts/` that use
the per-game measure (`04d`, `14e`, `14f`, `15b` to `24b`, `30` to `44` and `50`). The permutation and bootstrap steps use fixed seeds, so you
should get the same numbers I did. It takes a couple of minutes.

The other charts in `charts/` (`01` to `12`, apart from `04d`) are not rebuilt by these scripts. They were
drawn with my own chart styling code, which isn't in this repo.

## Data

Not included here (see above), but this is what the two files are, so the code makes sense.

Seasons 2006 through November 28, 2026. 2006 is the first season with complete box score penalties.

`team_games.csv` (33,275 rows) is games and box scores from CollegeFootballData.com.

| Column | Meaning |
|---|---|
| `season`, `game_id`, `date` | `game_id` is the ESPN / CFBD game id, date is US Eastern |
| `team`, `opponent` | the row is `team`'s side of the game, FBS teams only |
| `site` | `home`, `away` or `neutral` for `team` |
| `kickoff_hour_local` | kickoff on the stadium's clock, in hours (19.5 = 7:30 p.m.) |
| `penalties`, `penalty_yards` | accepted penalties on `team` from the official box score |

`penalty_flags.csv.gz` (186,925 rows) is each accepted penalty on a team in `team_games.csv` that shows up
in the play-by-play text, along with the line of text it came from. The text is from CollegeFootballData.com
for 2006-2014 and from ESPN for 2015-2026. Declined and offsetting penalties are left out.

| Column | Meaning |
|---|---|
| `season`, `game_id`, `team` | join to `team_games.csv` on `game_id` and `team` |
| `period` | quarter |
| `category` | penalty type, assigned by keyword from the play text |
| `play_text` | the play-by-play line |

The four types are the categories `False start`, `Delay of game`, `Illegal formation / motion` and
`Too many men / substitution`.

Pulling the penalty and the team out of the raw play-by-play was done before this repo and isn't reproduced
here. The raw line is kept in `play_text` so any row's category can be checked by eye.

## Method, briefly

The pool is road games at the home stadiums of the 16 current SEC members. Neutral-site games are out, so
Florida-Georgia in Jacksonville is not a Florida home game. Texas, Oklahoma, Texas A&M and Missouri are in
for all seasons. FCS visitors aren't in the data. That leaves 1,969 usable visiting team-games, 113 to 132
per stadium. A game with 0 penalties in the box score counts as 0 of every type. A game with box score
penalties but no play-by-play is left out.

The box score has the penalty count but not the types. The play-by-play has the types but misses a few
penalties (it is within one penalty of the box in 91% to 98% of games, depending on the stadium). So the
estimate for a game is box penalties times the type's share of the penalties found in that game's text.

From each game I subtract the same team's average in its other games that season (home, road and neutral).
A sloppy team gets compared with itself. Zero is not a normal road game, though. Across all FBS road games
the figure is +0.18.

The tests are a one-sample t test of Florida's games against zero and a Welch t test of Florida's games
against the other 15 stadiums' games, both repeated with permutation tests. Because Florida wasn't picked in
advance, there is also a "leader test": how often does the highest of 16 stadiums reach Florida's value when
the stadium labels are shuffled within season? Because the four types together is one of 15 ways of
counting, the Florida vs. other 15 p values are also given Holm-adjusted across the 15, and the leader test is
also run across all 15 at once (the min-p method). These are in `results/summary.txt`.

## Sources

Box scores, schedules and 2006-2014 play-by-play: CollegeFootballData.com.
2015-2026 play-by-play: ESPN.
