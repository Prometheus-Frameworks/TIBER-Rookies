# Rookie Alpha WR production and development

December 28, 2026 · Descriptive research edition · `wr-college-v1`

This build answers two questions. How much of the passing game did the receiver produce? When did he first clear a quarter of his team's receiving yards? The milestone is a research choice. It has no assigned predictive weight.

| Draft class | Selected WRs | College seasons | Ever reached 25% | Sept 1 ages supported at 25% | Actual NFL picks | At least one combine result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2027 watchlist | 16 | 55 | 16 | 13 | Pending | Pending |
| 2026 archive | 23 | 90 | 14 | 14 | 23 | 19 |

The 2027 watchlist does not confirm draft entry. The 2026 archive contains the receivers from the original 48-player snapshot. Neither selection defines a national reference pool. All 16 current receivers cleared 25% somewhere in their careers, so the simple yes/no flag cannot distinguish them.

## Reproduce the edition

The script uses the standard library and never fetches live data. Run these commands from the repository root.

```sh
python3 -m unittest discover -s tests -p test_wr_college.py
python3 scripts/build_wr_college.py
python3 scripts/build_wr_college.py --javascript > alpha-data.js
```

The default output is JSON. The last command wraps the same snapshot in a browser constant for a static consumer. Its UTF-8 SHA-256 including the trailing newline is `f0bc95f2c73fad8e6d4d44af850210cbd407a47b32e659910d3fd2b05f2bec44`. Regenerate after any reviewed revision. Do not hand-edit the generated data or route it into promoted exports. This build leaves all existing grades, manifests, runtime routes and model jobs alone.

## Inputs and definitions

- [2027 college evidence](../../data/college/wr_2027.json) and [2026 college evidence](../../data/college/wr_2026.json) are dated factual summaries. Each row links the player and team records. The bio establishes college entry and school changes. FBS rows use public CFBStats game logs, including all-purpose records for some zero-reception seasons. A school record documents Dixon's zero-appearance redshirt. For the four FCS or Division II seasons, the school totals exclude the linked postseason game boxes. The division travels with the row.
- Use matched regular-season schedules. Final windows are 12 games through November of 2026 or 2025. Player and team dates and game results were matched before aggregation. Earlier years use the actual schedule, including Virginia's ten games in 2022. Exclude conference championships, bowls and playoffs. For future years, check the schedule itself, since December can contain regular-season games. A later all-games total may differ from this fixed comparison.
- **Production** uses player receiving yards divided by team gross passing yards. Yards per team attempt divides the same numerator by team pass attempts. These measures share information. Neither measures targets or routes. Both are displayed separately and neither is blended into a score.
- **Availability** reports appearances divided by team games. The final-year split uses team totals in games where the player appeared. Exclude explicit DNPs only. Partial participation and zero-catch appearances count. Where prior partial-season denominators were not collected, the split is unknown. Never extrapolate it across missed games.
- **Development** starts at the first college year and continues through transfers, redshirts and changes of division. Compare integer totals before rounding. The first season reaching 25% is the primary milestone. A 20% alternative exposes sensitivity to the choice. Report the peak among observed seasons. A gap before a qualifying season changes the result to first observed. No recorded hit with a gap is incomplete. A missing denominator withholds its measure. Contradictory counts fail the build. A verified zero is distinct from missing evidence.
- **Age** is completed years on September 1 of the qualifying season. Each supported value has a public source for birth date or a dated birthday. No class-derived estimates. Becker, Jackson Harris and Wyatt Young have unknown ages in this edition. A change to the qualifying year requires a new age check. Age cannot discount measured production.
- [2026 post-draft evidence](../../data/college/wr_2026_postdraft.json) joins only after college processing. Each record has the actual franchise at selection, round and overall pick, with a draft tracker and combine results linked. The [NFL event schedule](https://www.nfl.com/_amp/2026-nfl-scouting-combine-dates-times-how-to-watch-and-more) places WR field work on February 28, 2026. Times are reported combine seconds, jumps are inches and bench is repetitions. The 53 recorded results exclude pro days, projections, GPS speeds and composite athletic ratings. A blank drill conveys no result in this edition. Timing instrumentation and individual bench dates are not inferred.

## Regression examples

- Smith reached 25% in 2024. Reed Harris first got there in 2026 after moving to Arizona State. At 20%, Harris qualifies in 2024. A two-season scan would miss early evidence.
- Duff had 774 receiving yards out of 2,381 team yards. The denominator falls to 1,818 in his eight appearances. Use the whole schedule for the milestone.
- Douglas earned 823 of 3,547 yards on 421 Texas Tech pass attempts in 2025. His missing legacy auxiliary profile cannot cut that production. His actual pick was 75. The older [input audit](../reports/2026-10-24-wr-te-target-evidence-contract-and-impact.md) gives background.
- The [combine table](https://www.cbssports.com/nfl/draft/news/2026-nfl-combine-results-full-list-measurements-40-times/) assigns the 40-inch vertical and 129-inch broad jump to Ja'Kobi Lane. Lemon has no verified drill here. The original 2026 release stays reproducible.

## Write-up review

The December 28 copy review names each receiver in the college notes. [Indiana’s biography](https://iuhoosiers.com/sports/football/roster/charlie-becker/20909) confirms Charlie Becker’s first catch against Old Dominion in 2025. For Jackson Harris, [Stanford’s 2024 biography](https://gostanford.com/sports/football/roster/season/2024/player/jackson-harris) and receiving logs place his first touchdown against TCU in 2024. These revisions leave all inputs to the calculations unchanged.

## Next editions and validation

Keep each edition reproducible by commit, including cutoff, roster, supporting URLs, formula version, old and new values, and correction reason. Store verified testing and actual draft events separately from frozen college inputs. Before recurring production, independently reconcile identities and splits with an approved source such as CFBD. The current summaries are reviewed inputs. The builder checks internal consistency and arithmetic and does not re-fetch source logs.

To backtest, first rebuild 2023–25 with a consistent pre-draft inclusion rule covering the population of interest, including undrafted receivers. Legacy hand-picked lists alone introduce selection bias. Freeze the target, treatment of zero-game years and missing outcomes, eligibility, and evaluation windows before fitting. A candidate outcome is first-two-season regular-season PPR points per scheduled team game. Use only completed windows. Compare share alone to share plus development in held-out draft years. Test actual picks as a separate post-draft baseline and add testing only where coverage supports it. Report uncertainty and coverage. Keep 2026 out of the two-year evaluation until that window closes. No overall grade or promotion is authorized by this build.
