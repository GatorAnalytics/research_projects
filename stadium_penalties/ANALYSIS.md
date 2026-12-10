# Do visiting teams get more pre-snap flags in the Swamp?

This is the write-up behind the post. Everything is 2006 through Nov. 28, 2026, and "stadium" means the home
stadium of one of the 16 current SEC teams.

## The finding

Visiting teams get more pre-snap flags at Florida than at any other SEC stadium.

"Pre-snap flags" is four penalty types added together: false start, delay of game, illegal formation / shift
/ motion, and too many men / illegal substitution. To keep the schedule from deciding the answer, each
visitor is compared with itself. I take its flags in that game and subtract what the same team averaged in
its other games that season. Zero means the visitor looked like its usual self.

Visitors at Florida average 2.86 of these flags a game against 2.05 in their other games. That is +0.81, the
biggest number of the 16 stadiums. Tennessee is next at +0.59, then Georgia at +0.58 and Missouri at +0.57.
The other 15 stadiums together average +0.35.

![Four types, above the visitor's own average](charts/14e_visitor_false_start_delay_motion_substitution_above_own_average.png)

Here is the same thing split by type. Florida's +0.81 is +0.40 delay of game, +0.23 false start, +0.12
formation or motion and +0.06 substitution. Delay of game is the big piece, and Florida is 1st of 16 on it.

![Four types stacked by type](charts/14f_visitor_false_start_delay_motion_substitution_by_type_above_own_average.png)

It also shows up without any adjustment. In plain flags per game, visitors at Florida get 2.84 of the four
types, again 1st of 16. Missouri and Tennessee are at 2.63, and the average FBS road team anywhere is 2.10.

![Four types per game, not adjusted](charts/04d_visitor_false_start_delay_motion_substitution.png)

## It doesn't depend on which flags you add up

Adding up four types is a choice, and a different choice could give a different answer. So I ran every
combination of the four: each type alone, the six pairs, the four trios, and all four together. That is 15
ways of counting. This grid has every stadium's rank for each one, with 1 meaning the most visitor flags
above the visitor's own average.

![Ranks for every combination](charts/50_stadium_ranks_by_flag_combination.png)

Florida's average rank across the 15 is 2.3. Nobody else is close. Tennessee is next at 4.9, then Texas and
Georgia at 5.5.

Florida is 1st in 8 of the 15 and never lower than 6th. Georgia is the only other stadium that is 1st more
than once (five times), but Georgia is also 15th or 16th in two of them. Florida is the only stadium in the
top six of every single column.

The eight where Florida is 1st are exactly the eight that include delay of game. In the seven without it,
Florida is 2nd, 2nd, 3rd, 4th, 5th, 5th and 6th. So delay of game is what puts Florida on top, and the other
three types keep it near the top.

Florida's numbers for each combination:

| Types | Florida | Rank of 16 | Other 15 stadiums |
|---|---|---|---|
| False start | +0.23 | 5 | +0.14 |
| Delay of game | +0.40 | 1 | +0.13 |
| Formation or motion | +0.12 | 4 | +0.06 |
| Substitution | +0.06 | 5 | +0.03 |
| False start + delay | +0.63 | 1 | +0.27 |
| False start + motion | +0.36 | 2 | +0.19 |
| False start + substitution | +0.29 | 6 | +0.16 |
| Delay + motion | +0.52 | 1 | +0.18 |
| Delay + substitution | +0.46 | 1 | +0.15 |
| Motion + substitution | +0.18 | 3 | +0.08 |
| False start + delay + motion | +0.75 | 1 | +0.32 |
| False start + delay + substitution | +0.69 | 1 | +0.29 |
| False start + motion + substitution | +0.41 | 2 | +0.22 |
| Delay + motion + substitution | +0.58 | 1 | +0.21 |
| All four | +0.81 | 1 | +0.35 |

One caution on the grid. The 15 combinations overlap a lot (delay of game is in eight of them), so the
average rank is a summary and not 15 separate wins.

## Is it more than luck?

With 16 stadiums somebody has to be first, so I tested it. These are for the four types together.

| Question | Answer |
|---|---|
| Is Florida's +0.81 different from the visitors' own average? | Yes, p < 0.001 |
| Is it different from the other 15 stadiums together (+0.35)? | Yes, p = 0.006 |
| Shuffle the stadium labels. How often is the top stadium of 16 this high? | 4% of the time |
| Is Florida different from Tennessee in 2nd place (+0.59)? | No, p = 0.34 |

So Florida is first, and it is clearly above the league as a whole. It can't be separated one on one from
the stadiums right behind it (Tennessee, Georgia, Missouri, Texas, Oklahoma, Auburn). For delay of game alone
the evidence is stronger: the shuffle test gives 0.2%.

## Methodology

**Games.** Every true road game by an FBS team at one of the 16 stadiums. Neutral sites are out, so
Florida-Georgia in Jacksonville is nobody's home game. Texas, Oklahoma, Texas A&M and Missouri count for all
21 seasons, including the years before they joined the SEC. FCS visitors aren't in the data. That is 1,961
visiting team-games with usable play-by-play, 113 to 131 per stadium. Florida has 117.

**Counting flags by type.** The official box score (CollegeFootballData.com) has how many accepted penalties
a team had, but not what they were. The play-by-play text has what they were, but misses one here and there.
So the number for a game is the box score total times that type's share of the flags found in the game's
text. These are estimates and not official counts. The text is within one flag of the box score in 97% of
Florida's games, and 91% to 98% at the other stadiums.

**Comparing a visitor with itself.** From each game I subtract the same team's average in its other games
that season (home, road and neutral, with that game left out). Zero is not what a normal road game looks
like, though. Across all FBS road games the figure is +0.18, because teams are a little sloppier on the road
everywhere. That is why the fair comparison for Florida is the other 15 stadiums (+0.35) and not zero.

**Tests.** A t test of Florida's games against zero, and a Welch t test of Florida's games against the games
at the other 15 stadiums, both repeated with permutation tests. Because I didn't pick Florida ahead of time,
there is also the shuffle test in the table above: mix up the stadium labels within each season and see how
often the top stadium comes out as high as Florida did.

**Checks.** I tried to break it a few ways. Counting straight from the play-by-play with no box score
scaling gives +0.80. Using only the visitor's other road games as the baseline gives +0.48, still 1st of 16.
Leaving out any one visiting team or any one season keeps it between +0.76 and +0.90. The numbers are in
`results/robustness.txt`.

**What this doesn't show.** It doesn't prove the crowd is the cause. Florida's own team also gets the most
delay of game flags at home of the 16 home teams, so the crowd, the officiating crews and how the play clock
is run in that building can't be pulled apart with this data. The lead is also strongest over the full 21
seasons. From 2015 on, Florida is still 1st in delay of game but 5th on the four types together. And none of
the p values are corrected for the number of things tested.

## Where things are

- `code/` has the scripts. `analysis.py` makes the tables (table 4 is the 15 combinations) and
  `robustness.py` makes the checks.
- `results/` is everything those scripts write.
- `charts/` has the charts on this page plus more: a stacked chart for every pair and trio (`15b` to `24b`)
  and night and day versions (`30` to `44`). They were drawn with my own chart styling code, which isn't in
  this repo. Florida's numbers on them are the same ones the scripts here produce.
- The two input data files are not in the repo. The README describes them, and I'll send them if you email me.

Data: CollegeFootballData.com (box scores, schedules, 2006-2014 play-by-play) and ESPN (2015-2026
play-by-play).
