# 2027 NFL Draft · WR working board

[Research program](https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211) · [First comparison and sources](https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211#issuecomment-7963519556) · [December 22 snapshot](2026-12-22.csv)

**December 22, 2026 · Opening review.** Four WRs screened, two profiles to study, one reported declaration. All four remain ungraded. This is a partial watchlist in review. Row order carries no rank.

**[Open the Smith and Harris film queue](scouting-queue.md)** · Game clocks, comparison plays and review instructions. The December 22 snapshot remains frozen.

## Who warrants a profile?

| Receiver | Entry evidence | First read | What would move the evaluation? |
| --- | --- | --- | --- |
| Reed Harris · Arizona State | [Declaration reported Dec 18](https://sports.yahoo.com/nfl/articles/asu-football-standout-decides-declare-232855914.html). League confirmation pending here. | [97.0 receiving yards per game](https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211#issuecomment-7963519556) after removing his two biggest games. | Chart early route wins vs late contested chances. Compare his 23 targets against Arizona with his chances against Texas A&M and in a lower-volume game. |
| Jeremiah Smith · Ohio State | [Decision pending Dec 20](https://www.elevenwarriors.com/ohio-state-football/2026/12/166374/jeremiah-smith-luke-montgomery-austin-siereveld-among-ohio-state-players-still-mulling-nfl-draft-decisions). No declaration verified at cutoff. | [114.9 yards per game](https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211#issuecomment-7963519556) on the same test. Deeper catch locations account for an estimated 64 of his 82 extra yards against Nebraska compared with USC. | Replay his three catches at least 30 yards downfield against Nebraska. Look for separation, coverage errors or design. Include unsuccessful targets before grading. |

Both production checks use 12 regular-season games through November 28, 2026, less each receiver’s two highest-yardage games. [Research Q2–Q3](https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211#issuecomment-7963519556) retains the individual games, play calculations, alternatives and limits. The comparison is descriptive. The prospect pool is too narrow for a class rank.

## Who stays visible outside the comparison?

| Receiver | Disposition | Reopen when |
| --- | --- | --- |
| Mario Craver · Texas A&M | Hold. [Reported portal plans on Dec 22](https://sports.yahoo.com/college-football/articles/texas-m-junior-wr-plans-165620616.html). Preserve his [prior school](https://12thman.com/sports/football/roster/season/2026/player/mario-craver) and current identifiers. | A declaration, verified transfer or return changes the timeline. A portal report alone establishes no destination. |
| Malachi Toney · Miami | Devy watch, ordinarily 2028 at the earliest. [Miami’s 2025 entry record](https://miamihurricanes.com/sports/football/roster/player/malachi-toney) and the [NFL rule](https://operations.nfl.com/calendar-events/nfl-draft/nfl-draft-rules) outweigh the discovery year for this decision. | New eligibility evidence or the next draft cycle. Keep the original seed untouched. |

## How to read the snapshot

Each dated CSV records what was available at that review. Start at [Research question Q1](https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211#issuecomment-7963519556) for the identity evidence. Use only this folder for these manual reviews. Nothing here feeds Rookie Alpha, Devy ingestion, exports or the app.

- **Identity.** Compare the [manual seed](https://github.com/Prometheus-Frameworks/TIBER-Rookies/blob/57908d14f42ba740270bd5e242813a9fbf7e0e85/data/raw/2027_watchlist_seed.json) with the [November 11 discovery pool](https://github.com/Prometheus-Frameworks/TIBER-Rookies/blob/57908d14f42ba740270bd5e242813a9fbf7e0e85/data/raw/2027_shadow_pool.json) at [57908d1](https://github.com/Prometheus-Frameworks/TIBER-Rookies/commit/57908d14f42ba740270bd5e242813a9fbf7e0e85). Zero of three seed IDs match directly. Each name has one candidate WR row with compatible school context, including the two Miami labels, `Miami (FL)` and `Miami`. Harris has no row in that seed. The four pool CFBD IDs are unique within this snapshot’s source pool. These are proposed local matches. Preserve both IDs, confirm the provider record before reuse and hold any ambiguous match. Never match on name alone.
- **Class.** The [discovery screen](../prospect-discovery-pipeline-design.md) uses a roster-tenure proxy and admits some younger breakouts. Keep discovery year, declaration, league approval and actual selection distinct. A school change should trigger an identity check.
- **Unknowns.** Empty CSV fields mean unavailable or unassessed, including a missing seed ID. A blank grade, rank or pick has no numeric meaning. The snapshot records a suggested disposition. Receiving review is pending.
- **Reuse.** If a second repo needs these identities, send Data the exact source rows and request a verified mapping. The local matches here carry no shared identity authority.

## Weekly review through draft day

1. **Check the class.** Revisit the sources and link new evidence in [Research](https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211). First manual review target is December 25. Check the [NFL calendar](https://operations.nfl.com/calendar-events/nfl-important-dates) for the January 5, 20 and 29 lists sent to clubs. Verify any accessible league evidence before marking a player approved. Silence leaves the status open.
2. **Review one football question.** Name the alternative explanation, let another reader challenge it, then record the decision to add, move, hold or decline. Keep the grade independent of outside rankings. The seed already contains opinions, so this opening review cannot claim blind evaluation.
3. **Save Friday’s edition.** Create a new dated CSV from the preceding edition. Preserve previous snapshots. Record a reason even if a player holds. Save the scouting view before adding any market comparison. Compare ranks only for the same position and a comparable cohort at a documented cutoff. Follow the [source policy](../legal/external-source-hygiene-policy.md). Leave market fields empty without a permitted source and link its provenance in Research before use.
4. **Keep projections separate.** Put projected overall pick ranges and possible teams in the mock view with a dated pick-ownership source. The [Alpha contract](../export-contract.md) already includes a draft-capital proxy. A mock change alone cannot move the independent scouting grade. Leave format-specific fantasy value to a separate comparison.
5. **Return the decision.** Link the specific board revision, reviewer disposition and next question back to Research. A prepared PR remains pending. At draft time freeze the final pre-draft view, then attach [verified selections](../draft-results-provenance.md) in a later edition. Ask which player roles the landing spot makes plausible, then test them during the season.

Manual review only. Existing operator decisions on scoring, promotion and handoff remain in place. OpenAI Codex prepared the opening edition from Joe’s December 22 direction. Cryptographic verification of human authorship was unavailable.
