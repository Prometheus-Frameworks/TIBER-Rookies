# 2027 WR scouting queue

[Case records](scouting-queue.json) · [Frozen opening board](2026-12-22.csv) · [Research question](https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211#issuecomment-7964408676)

**December 24, 2026 · Two film assignments.** Both need a first viewing. Both grades and ranks stay open. The scouting queue stays separate from model inputs, Devy, exports and the app.

Start with one three-snap sequence per receiver. Pause as the quarterback commits. Say what the receiver did, what the nearest defender did and whether a throwing lane existed then. Watch the finish separately. A breakup can follow a good route. A touchdown can follow a missed assignment.

Use the play-start game clock. The linked highlight cuts may skip snaps or hide a release. Mark that phase unseen. A pass to somebody else only gives a place to look for the receiver.

## Jeremiah Smith

Ohio State at Nebraska · November 21 · [Play log](https://ohiostatebuckeyes.com/sports/football/stats/2026/nebraska/boxscore/22224) · [Extended highlights](https://www.youtube.com/watch?v=eOy6r7CZeXs)

**First sequence** · Start at Q4 7:40. The ball stays at the Ohio State 25 for three plays. Does Smith cause the defender to change direction before the window opens?

| Rep | Clock | Down and spot | Check on film |
| --- | --- | --- | --- |
| NEB-B | Q4 7:40 | 1st & 10, OSU25 | Throw to Roberts. Locate Smith and confirm he ran a route before counting it. |
| NEB-06 | Q4 7:34 | 2nd & 10, OSU25 | Breakup. Is the defender in position throughout or recovering late? |
| NEB-07 | Q4 7:25 | 3rd & 10, OSU25 | [30-yard completion](https://www.youtube.com/watch?v=ADU043fco74&t=169s). Which defender moves first? Check the space available before the break. |
| NEB-01 | Q1 11:52 | 3rd & 4, OSU33 | [67-yard TD](https://www.youtube.com/watch?v=ADU043fco74&t=28s). Separate the release, safety help and yards after the catch. |
| NEB-04 | Q2 1:00 | 1st & 10, NEB31 | [31-yard TD](https://www.youtube.com/watch?v=ADU043fco74&t=99s). Would the same window work with an ordinary throw? |

**Challenge the read** · [USC, Q3 3:47](https://ohiostatebuckeyes.com/sports/football/stats/2026/usc/boxscore/22221) from OSU41. Check the deep incompletion for separation, footing, contact and ball placement.

Ohio State lists [94 catches, 1,572 yards and 20 TDs](https://ohiostatebuckeyes.com/sports/football/roster/jeremiah-smith/13335) in 12 games. Keep the profile conditional. The [December 22 entry report](https://sports.yahoo.com/college-football/articles/know-jeremiah-smiths-future-wide-194252396.html) leaves his decision open.

## Reed Harris

Arizona State at Arizona · November 28 · [Play log](https://arizonawildcats.com/sports/football/stats/2026/arizona-state/boxscore/31660) · [FOX highlights](https://www.youtube.com/watch?v=H8y5-GUls7s) · [ESPN highlights](https://www.youtube.com/watch?v=4QHQa3CnVlU)

**First sequence** · Start at Q2 0:40. Compare two throws from the four. Then watch the third-quarter score from the three. When does Harris have space, and can the defender recover?

| Rep | Clock | Down and spot | Check on film |
| --- | --- | --- | --- |
| ARI-A | Q2 0:40 | 4th & 5, ASU49 | Throw to Vines-Bright. Find Harris, then check route, block or unseen. |
| ARI-10 | Q2 0:30 | 1st & goal, ARI4 | Boss breakup. Freeze before contact and check the space available. |
| ARI-11 | Q2 0:28 | 2nd & goal, ARI4 | Another Boss breakup. Compare the release and throw location with the last rep. |
| ARI-16 | Q3 5:44 | 3rd & goal, ARI3 | 3-yard TD. Verify the defender, leverage and placement before comparing the finish. |
| ARI-01 | Q1 11:19 | 3rd & 5, ASU30 | 70-yard TD. Identify when the window first opens and the first free tackler. |

**Challenge the read** · [BYU, Q1 1:31](https://big12sports.com/boxscore.aspx?id=JcLFfL9RUu0H5ystoOMbjetIb%2B4rf85jh0EXvDMaKl0XzODpTGG4K9HaIXFQc03OXEpSquTQMEs9GAPf1K08PKkjLzgKMqtay9%2FvnwRnfe9Qiv41HXyqf3DJr6W31mhkYInrfDkSsNJtX%2BpCtjpUnA%3D%3D&path=football) from BYU15. Look for actual safety help on the end-zone breakup. Compare the release with [Texas A&M](https://www.youtube.com/watch?v=OrUKy-ADu_o), using the [opening study](https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211#issuecomment-7963519556) for game context.

[Arizona State](https://thesundevils.com/news/2026/12/19/football-heads-to-louisiana-for-first-time-to-take-part-in-50th-independence-bowl) confirms a December 18 declaration and 82 catches, 1,332 yards and 13 TDs in the regular season. League confirmation stays open.

## Record a review

Keep a private log per reader. One entry per player and snap. Use the same rep ID for a replay.

| Rep and source time | Visible action and response | Window at throw | Likely cause | Finish | Rival explanation or missing angle |
| --- | --- | --- | --- | --- | --- |
| | | Open / tight / unseen | Receiver / design / coverage / mixed / none / unknown | | |

Keep observed losses and visible untargeted routes. Exclude nullified plays. This sample cannot give a route rate. Save each reader’s interpretation before comparing. Keep the strongest contrary rep and the next question even on a hold.

Move a case from `film_ready` to `in_review` when viewing starts. Use `second_read` when a sourced assessment is ready to challenge. Only the operator closes a case with a dated decision, reason and evidence link. Follow the [board process](README.md) for a new dated edition and return a link to Research. Preserve older editions. Craver and Toney retain their existing dispositions outside this queue.

## Pool checks

The regular-season lines above are public school evidence through November 28. They never replace observations in the CFBD pool. Keep draft status, provider identity and grades separate.

From the repository root, `python3 -m scripts.build_scouting_queue` prints the two records with their verified local keys, the pool run date and screening counts. Add `--show-leads` for the alphabetical list of flagged WRs outside the whole dated board. These names are leads only. The command is offline and writes nothing.

A fresh CFBD run needs `CFBD_API_KEY` in the environment. Each attempt makes roughly 420 API calls across three roster seasons and 2026 statistics. Keep the API cache and reader notes private. The staging step changes no tracked data.

Run once from the repository root in a configured checkout.

```bash
candidate_dir="$(python3 -m scripts.stage_2027_discovery)" || exit 1
python3 -m scripts.build_scouting_queue --pool "$candidate_dir/2027_shadow_pool.json"
cat "$candidate_dir/summary.json"
```

The summary separates retained rows from refreshed records. The WR screen excludes retained flags. Stage a review of the derived pool only after checking coverage and both identities. A successful fetch establishes when data arrived. It cannot establish the last game included.
