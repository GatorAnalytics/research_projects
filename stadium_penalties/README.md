# Visiting team pre-snap penalties at SEC stadiums, 2006-2026

Do visiting teams commit more pre-snap penalties in some SEC stadiums than in others, and is Florida one of
them? This folder has the code, the results and the write-up.

**The write-up, with the charts, is in [ANALYSIS.md](ANALYSIS.md).** Start there if you came from the post.

"Pre-snap penalties" means four types together: false start, delay of game, illegal formation / shift /
motion, and too many men / illegal substitution.

## The result in one screen

Visiting teams at Florida commit 0.81 more of these a game than the same teams average in their other games
that season (2.86 against 2.05, 117 games). That is the largest figure of the 16 stadiums. The other 15
average +0.35.

| Comparison | Result |
|---|---|
| Florida vs. the visitors' own average | +0.81, p < 0.001 |
| Florida vs. the other 15 stadiums together | +0.81 against +0.35, p = 0.006 |
| Chance that the top stadium of 16 is this high by luck | p = 0.04 |
| Florida vs. Tennessee (2nd, +0.59) | p = 0.34 |

So Florida is first and clearly above the group as a whole, but it can't be told apart from the next six
stadiums one at a time (Tennessee, Georgia, Missouri, Texas, Oklahoma, Auburn). Most of the gap is delay of
game: +0.40 at Florida against +0.13 elsewhere, p = 0.002. Florida is 1st of 16 in every combination of the
four types that includes delay of game and in none that leave it out.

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
```

Those three rebuild everything in `results/`. The permutation and bootstrap steps use fixed seeds, so you
should get the same numbers I did. It takes under a minute.

The charts in `charts/` are not rebuilt by these scripts. They were drawn with my own chart styling code,
which isn't in this repo.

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
for all seasons. FCS visitors aren't in the data. That leaves 1,961 visiting team-games with usable
play-by-play, 113 to 131 per stadium.

The box score has the penalty count but not the types. The play-by-play has the types but misses a few
penalties (it is within one penalty of the box in 91% to 98% of games, depending on the stadium). So the
estimate for a game is box penalties times the type's share of the penalties found in that game's text.

From each game I subtract the same team's average in its other games that season (home, road and neutral).
A sloppy team gets compared with itself. Zero is not a normal road game, though. Across all FBS road games
the figure is +0.18.

The tests are a one-sample t test of Florida's games against zero and a Welch t test of Florida's games
against the other 15 stadiums' games, both repeated with permutation tests. Because Florida wasn't picked in
advance, there is also a "leader test": how often does the highest of 16 stadiums reach Florida's value when
the stadium labels are shuffled within season?

## Sources

Box scores, schedules and 2006-2014 play-by-play: CollegeFootballData.com.
2015-2026 play-by-play: ESPN.
