# Do visiting teams get more pre-snap flags in the Swamp?

This is the write-up behind the post. Everything is 2006 through Nov. 28, 2026, and "stadium" means the home
stadium of one of the 16 current SEC teams.

## The finding

Visiting teams get more pre-snap flags at Florida than at any other SEC stadium.

"Pre-snap flags" is four penalty types added together: false start, delay of game, illegal formation / shift
/ motion, and too many men / illegal substitution. To keep the schedule from deciding the answer, each
visitor is compared with itself. I take its flags in that game and subtract what the same team averaged in
its other games that season. Zero means the visitor looked like its usual self.

Visitors at Florida average 2.86 of these flags a game against 2.04 in their other games. That is +0.82, the
biggest number of the 16 stadiums. Tennessee is next at +0.60, then Georgia at +0.59 and Missouri at +0.58.
The other 15 stadiums together average +0.35.

![Four types, above the visitor's own average](charts/14e_visitor_false_start_delay_motion_substitution_above_own_average.png)

Here is the same thing split by type. Florida's +0.82 is +0.40 delay of game, +0.24 false start, +0.12
formation or motion and +0.06 substitution. Delay of game is the big piece, and Florida is 1st of 16 on it.

![Four types stacked by type](charts/14f_visitor_false_start_delay_motion_substitution_by_type_above_own_average.png)

It also shows up without any adjustment. In plain flags per game, visitors at Florida get 2.86 of the four
types, again 1st of 16. Georgia is next at 2.63, then Missouri and Tennessee at 2.61, and the average FBS road
team anywhere is 2.09.

![Four types per game, not adjusted](charts/04d_visitor_false_start_delay_motion_substitution.png)

## It doesn't depend on which flags you add up

Adding up four types is a choice, and a different choice could give a different answer. So I ran every
combination of the four: each type alone, the six pairs, the four trios, and all four together. That is 15
ways of counting. This grid has every stadium's rank for each one, with 1 meaning the most visitor flags
above the visitor's own average.

![Ranks for every combination](charts/50_stadium_ranks_by_flag_combination.png)

Florida's average rank across the 15 is 2.3. Nobody else is close. Tennessee is next at 4.9, then Georgia at 5.4 and
Texas at 5.5.

Florida is 1st in 8 of the 15 and never lower than 6th. Georgia is the only other stadium that is 1st more
than once (five times), but Georgia is also 15th or 16th in two of them. Florida is the only stadium in the
top six of every single column.

The eight where Florida is 1st are exactly the eight that include delay of game. In the seven without it,
Florida is 2nd, 2nd, 3rd, 4th, 5th, 5th and 6th. So delay of game is what puts Florida on top, and the other
three types keep it near the top.

Florida's numbers for each combination:

| Types | Florida | Rank of 16 | Other 15 stadiums |
|---|---|---|---|
| False start | +0.24 | 5 | +0.14 |
| Delay of game | +0.40 | 1 | +0.13 |
| Formation or motion | +0.12 | 4 | +0.06 |
| Substitution | +0.06 | 5 | +0.03 |
| False start + delay | +0.64 | 1 | +0.26 |
| False start + motion | +0.36 | 2 | +0.19 |
| False start + substitution | +0.30 | 6 | +0.16 |
| Delay + motion | +0.52 | 1 | +0.18 |
| Delay + substitution | +0.46 | 1 | +0.15 |
| Motion + substitution | +0.18 | 3 | +0.08 |
| False start + delay + motion | +0.76 | 1 | +0.32 |
| False start + delay + substitution | +0.70 | 1 | +0.29 |
| False start + motion + substitution | +0.42 | 2 | +0.22 |
| Delay + motion + substitution | +0.58 | 1 | +0.21 |
| All four | +0.82 | 1 | +0.35 |

One caution on the grid. The 15 combinations overlap a lot (delay of game is in eight of them), so the
average rank is a summary and not 15 separate wins.

## Is it more than luck?

With 16 stadiums somebody has to be first, so I tested it. These are for the four types together.

| Question | Answer |
|---|---|
| Is Florida's +0.82 different from the visitors' own average? | Yes, p < 0.001 |
| Is it different from the other 15 stadiums together (+0.35)? | Yes, p = 0.005 |
| Shuffle the stadium labels. How often is the top stadium of 16 this high? | 4% of the time |
| Is Florida different from Tennessee in 2nd place (+0.60)? | No, p = 0.33 |

So Florida is first, and it is above the league as a whole. It can't be separated one on one from the
stadiums right behind it (Tennessee, Georgia, Missouri, Texas, Oklahoma, Auburn). For delay of game alone the
evidence is stronger: the shuffle test gives 0.1%.

**Adjusting for the number of tests.** The four types together is one of the 15 ways of counting above, and
looking at 15 raises the chance that one of them looks good by luck. Adjusted for that:

| Florida vs. the other 15 stadiums together | p | Adjusted across the 15 ways of counting | Adjusted across the 15, each split night and day (45) |
|---|---|---|---|
| All four types | 0.005 | 0.05 | 0.19 |
| Delay of game | 0.002 | 0.03 | 0.09 |

The adjustment is Holm's method. For the shuffle test, running it on all 15 ways of counting at once takes the
4% for the four types to 25%, and the 0.1% for delay of game to 0.4%. One on one, after adjusting for the 15
other stadiums, Florida is clearly above only Mississippi State and South Carolina.

So the comparison with the other 15 stadiums together holds up for delay of game and is borderline for the
four types. "Florida is 1st" on the four types is not something the shuffle test can separate from luck once
the choice of measure is allowed for. Delay of game is.

## Methodology

**Games.** Every true road game by an FBS team at one of the 16 stadiums. Neutral sites are out, so
Florida-Georgia in Jacksonville is nobody's home game. Texas, Oklahoma, Texas A&M and Missouri count for all
21 seasons, including the years before they joined the SEC. FCS visitors aren't in the data. That is 1,969
usable visiting team-games, 113 to 132 per stadium. Florida has 117.

**Counting flags by type.** The official box score (CollegeFootballData.com) has how many accepted penalties
a team had, but not what they were. The play-by-play text has what they were, but misses one here and there.
So the number for a game is the box score total times that type's share of the flags found in the game's
text. A game with 0 penalties in the box score counts as 0 of every type,
and a game with box score penalties but no play-by-play is left out. These are estimates and not official
counts. The text is within one flag of the box score in 97% of
Florida's games, and 91% to 98% at the other stadiums.

**Comparing a visitor with itself.** From each game I subtract the same team's average in its other games
that season (home, road and neutral, with that game left out). Zero is not what a normal road game looks
like, though. Across all FBS road games the figure is +0.18, because teams are a little sloppier on the road
everywhere. That is why the fair comparison for Florida is the other 15 stadiums (+0.35) and not zero.

**Tests.** A t test of Florida's games against zero, and a Welch t test of Florida's games against the games
at the other 15 stadiums, both repeated with permutation tests. Because I didn't pick Florida ahead of time,
there is also the shuffle test in the table above: mix up the stadium labels within each season and see how
often the top stadium comes out as high as Florida did. The adjusted p values are Holm's method for the t
tests and, for the shuffle test, the same shuffles run on all 15 ways of counting at once (min-p).

**Checks.** I tried to break it a few ways. Counting straight from the play-by-play with no box score
scaling gives +0.81. Using only the visitor's other road games as the baseline gives +0.49, still 1st of 16.
Leaving out any one visiting team or any one season keeps it between +0.77 and +0.91. The numbers are in
`results/robustness.txt`.

**What this doesn't show.** It doesn't prove the crowd is the cause. Florida's own team also gets the most
delay of game flags at home of the 16 home teams, so the crowd, the officiating crews and how the play clock
is run in that building can't be pulled apart with this data. The lead is also strongest over the full 21
seasons. From 2015 on, Florida is still 1st in delay of game but 5th on the four types together. Visitors at
Florida also aren't flagged more in total: counting every penalty in the box score, they are +0.30 above
their own average, 5th of 16, against +0.16 at the other 15 (p = 0.62). What is different is the share of
their flags that are pre-snap.

## Where things are

- `code/` has the scripts. `analysis.py` makes the tables (table 4 is the 15 combinations) and
  `robustness.py` makes the checks.
- `results/` is everything those scripts write.
- `charts/` has the charts on this page plus more: a stacked chart for every pair and trio (`15b` to `24b`)
  and night and day versions (`30` to `44`). `code/charts.py` rebuilds these and the charts on this page.
  The rest (`01` to `12`, apart from `04d`) were drawn with my own chart styling code, which isn't in this
  repo.
- The two input data files are not in the repo. The README describes them, and I'll send them if you email me.

Data: CollegeFootballData.com (box scores, schedules, 2006-2014 play-by-play) and ESPN (2015-2026
play-by-play).
