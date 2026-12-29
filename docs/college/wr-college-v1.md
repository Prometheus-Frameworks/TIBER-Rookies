# Rookie Alpha WR production and development

December 28, 2026 · Descriptive research edition · `wr-college-v1`

This build answers two questions. How much of the passing game did the receiver produce? When did he first clear a quarter of his team's receiving yards? The milestone is a research choice. It has no assigned predictive weight.

| Draft class | Selected WRs | College seasons | Ever reached 25% | Sept 1 ages supported at 25% | Actual NFL picks | At least one combine result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2027 watchlist | 16 | 55 | 16 | 13 | Pending | Pending |
| 2026 archive | 23 | 90 | 14 | 14 | 23 | 19 |
| 2025 archive | 31 | 132 | 24 | 24 | 31 | 27 |
| 2024 archive | 35 | 150 | 22 | 22 | 35 | 30 |
| 2023 archive | 33 | 137 | 23 | 23 | 33 | 31 |

The 2027 watchlist does not confirm draft entry. The 2026 archive contains the receivers from the original 48-player snapshot. Neither selection defines a national reference pool. All 16 current receivers cleared 25% somewhere in their careers, so the simple yes/no flag cannot distinguish them.

## Reproduce the edition

The script uses the standard library and never fetches live data. Run these commands from the repository root.

```sh
python3 -m unittest discover -s tests -p test_wr_college.py
python3 scripts/build_wr_college.py
python3 scripts/build_wr_college.py --javascript > alpha-data.js
```

The default output is JSON. The last command wraps the same snapshot in a browser constant for a static consumer. Its UTF-8 SHA-256 including the trailing newline is `a256010f4e3821c0568a920f7281f2d8d16702115b3d27b423bad36fc42ea3be`. Regenerate after any reviewed revision. Do not hand-edit the generated data or route it into promoted exports. This build leaves all existing grades, manifests, runtime routes and model jobs alone.

## Inputs and definitions

- [2027 college evidence](../../data/college/wr_2027.json) and [2026 college evidence](../../data/college/wr_2026.json) are dated factual summaries. Each row links the player and team records. The bio establishes college entry and school changes. FBS rows use public CFBStats game logs, including all-purpose records for some zero-reception seasons. A school record documents Dixon's zero-appearance redshirt. For the four FCS or Division II seasons, the school totals exclude the linked postseason game boxes. The division travels with the row.
- [2023](../../data/college/wr_2023.json), [2024](../../data/college/wr_2024.json) and [2025](../../data/college/wr_2025.json) add 419 player-seasons, including 36 outside FBS. Each has a receiving line, team yards and team attempts. Four documented cancellations advance college year without adding zeroes or leaving unresolved gaps. Count spring 2021 schedules played for 2020 in their designated season. Each of the 99 final seasons includes the games-played split. The drafted sample is defined below.
- Use matched regular-season schedules. The 2027 and 2026 classes have final windows of 12 games through November of 2026 or 2025. Player and team dates and game results were matched before aggregation. Earlier years use the actual schedule, including Virginia's ten games in 2022. Exclude conference championships, bowls and playoffs. For future years, check the schedule itself, since December can contain regular-season games. A later all-games total may differ from this fixed comparison.
- **Production** uses player receiving yards divided by team gross passing yards. Yards per team attempt divides the same numerator by team pass attempts. These measures share information. Neither measures targets or routes. Both are displayed separately and neither is blended into a score.
- **Availability** reports appearances divided by team games. The final-year split uses team totals in games where the player appeared. Exclude explicit DNPs only. Partial participation and zero-catch appearances count. Where prior partial-season denominators were not collected, the split is unknown. Never extrapolate it across missed games.
- **Development** starts at the first college year and continues through transfers, redshirts and changes of division. Compare integer totals before rounding. The first season reaching 25% is the primary milestone. A 20% alternative exposes sensitivity to the choice. Report the peak among observed seasons. A gap before a qualifying season changes the result to first observed. No recorded hit with a gap is incomplete. A missing denominator withholds its measure. Contradictory counts fail the build. A verified zero is distinct from missing evidence.
- **Age** is completed years on September 1 of the qualifying season. Each supported value has a public source for birth date or a dated birthday. No class-derived estimates. Becker, Jackson Harris and Wyatt Young have unknown ages in this edition. A change to the qualifying year requires a new age check. Age cannot discount measured production.
- [2026 post-draft evidence](../../data/college/wr_2026_postdraft.json) joins only after college processing. Each record has the actual franchise at selection, round and overall pick, with a draft tracker and combine results linked. The [NFL event schedule](https://www.nfl.com/_amp/2026-nfl-scouting-combine-dates-times-how-to-watch-and-more) places WR field work on February 28, 2026. Times are reported combine seconds, jumps are inches and bench is repetitions. The 53 recorded 2026 results exclude pro days, projections, GPS speeds and composite athletic ratings. A blank drill conveys no result in this edition. Timing instrumentation and individual bench dates are not inferred.

- The [2023](../../data/college/wr_2023_postdraft.json), [2024](../../data/college/wr_2024_postdraft.json) and [2025](../../data/college/wr_2025_postdraft.json) event files add 310 combine results across 88 receivers. Public results tables include Eat Drink and Sleep Football and Down by Down. Each event carries its source links. Use the selecting franchise, including trades on draft night. No pro days or third-party grades enter the edition.

## Historical cohort

Use the complete WR lists from the year-specific NFL Skybox position tables for [2023](https://nflskybox.com/nflDraftByPosition.php?pid=4&sid=2023), [2024](https://nflskybox.com/nflDraftByPosition.php?pid=4&sid=2024) and [2025](https://nflskybox.com/nflDraftByPosition.php?pid=4&sid=2025), cross-checked against draft records. Retain [Travis Hunter](https://www.jaguars.com/news/k000238-no-2-overall-wr-db-travis-hunter-is-the-selection) as a separately identified two-way case in the original 2025 TIBER WR set. That gives 33, 35 and 31 cards. Freeze selection by draft year and overall pick. A later NFL position, injury or roster decision cannot remove a player.

- Miami listed [Elijah Higgins](https://www.miamidolphins.com/draft/2023/) at WR and [signed him as a TE](https://www.miamidolphins.com/news/miami-dolphins-sign-trio-of-draft-picks). Mark him as a crossover.
- [Tommy Mellott](https://www.raiders.com/news/tommy-mellott-raiders-select-quarterback-213-pick-2025-nfl-draft-montana-state) played quarterback in college and is outside the fixed position table. Do not manufacture a WR profile from his passing stats.
- This population answers a question about drafted WRs. It cannot resolve pre-draft selection bias, supply a national percentile or describe undrafted players. The 2026 archive and the 2027 watchlist remain separate selected cohorts.

## Reproduce the historical inputs

```sh
python3 scripts/build_wr_inputs.py > wr_inputs.csv
cmp wr_inputs.csv data/college/evaluation/wr_inputs.csv
```

The [CSV](../../data/college/evaluation/wr_inputs.csv) contains one row per receiver with college evidence, drill results and draft events only. The [input hashes](../../data/college/evaluation/wr_inputs_snapshot.json) cover the six historical input files, both scripts and this document. The command fails on drift. Review evidence changes and refresh the hashes for a new edition. Preserve old revisions in version control.

- `share`, `active_share` and `peak_observed` are fractions. `ypta` and `active_ypta` use team attempts. `first_25` and `first_20` count from college entry. Read the status before interpreting a blank. `age_at_25` applies only to a confirmed first crossing.
- `nfl_pick`, `nfl_round`, `nfl_team` and six drills are separate from college evidence. Eleven players have no verified combine drills. Blank drills remain missing.

## Regression examples

- Smith reached 25% in 2024. Reed Harris first got there in 2026 after moving to Arizona State. At 20%, Harris qualifies in 2024. A two-season scan would miss early evidence.
- Duff had 774 receiving yards out of 2,381 team yards. The denominator falls to 1,818 in his eight appearances. Use the whole schedule for the milestone.
- Douglas earned 823 of 3,547 yards on 421 Texas Tech pass attempts in 2025. His missing legacy auxiliary profile cannot cut that production. His actual pick was 75. The older [input audit](../reports/2026-10-24-wr-te-target-evidence-contract-and-impact.md) gives background.
- The [combine table](https://www.cbssports.com/nfl/draft/news/2026-nfl-combine-results-full-list-measurements-40-times/) assigns the 40-inch vertical and 129-inch broad jump to Ja'Kobi Lane. Lemon has no verified drill here. The original 2026 release stays reproducible.

- In 2021 Jalen Royals played 10 of Georgia Military’s 11 games. Use the linked opener participation sheet over the later college bio. His 92 yards count against 1,802 team yards for share and 1,632 for the appearance split.
- Puka Nacua cleared 20% in year three and never reached 25% on the full schedule. Keep both milestones even where they disagree.
- Xavier Hutchinson’s 2018 line uses Blinn’s cumulative table and the two linked postseason boxes. Blinn lists him as Hutchins. The later Iowa State biography gives a different reception total. The contemporaneous season record takes precedence.

## Write-up review

The December 28 copy review names each receiver in the college notes. [Indiana’s biography](https://iuhoosiers.com/sports/football/roster/charlie-becker/20909) confirms Charlie Becker’s first catch against Old Dominion in 2025. For Jackson Harris, [Stanford’s 2024 biography](https://gostanford.com/sports/football/roster/season/2024/player/jackson-harris) and receiving logs place his first touchdown against TCU in 2024. These revisions leave all inputs to the calculations unchanged.

## Next editions and validation

Keep each edition reproducible by commit, including cutoff, roster, supporting URLs, formula version, old and new values, and correction reason. Store verified testing and actual draft events separately from frozen college inputs. Before recurring production, independently reconcile identities and splits with an approved source such as CFBD. The current summaries are reviewed inputs. The builder checks internal consistency and arithmetic and does not re-fetch source logs.

An analysis of all pre-draft prospects needs a broader, consistently selected group including undrafted receivers. Keep 2026 out of the two-year evaluation until that window closes. No overall grade or promotion is authorized by this build.
