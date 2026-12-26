# Detector scores: Beat Lens v2 against the table

Scored 2026-12-26 by `evaluate.py` (mir_eval pairwise F, plus boundary
hit-rate F at the standard tolerance windows). These are the baseline
numbers every future detector version is graded against: re-run
`evaluate.py` after any change, and no row may regress.

| row | pairwise F | hit F @0.5s | hit F @3s |
|---|---|---|---|
| test_track | 0.978 | 1.000 | 1.000 |
| Discoverycore1 | 1.000 | 1.000 | 1.000 |
| foreign (verified skeleton) | 0.435 | 0.400 | 0.600 |
| first_loop (oracle) | 0.663 | 0.000 | 0.000 |
| lovbug_the_beginning | unscored | no verified reference exists | |

How to read the two imperfect rows, honestly:

- **foreign** is scored against its verified skeleton only (entrance
  14.0s, drop 27.1s, outro 89.0s). All three events are caught within
  3 seconds (recall 1.0 at the 3s window). At the strict 0.5s window
  the drop lands about 0.5s late and the outro about 0.6s early, and
  the five middle boundaries, which no ears have graded yet, count
  against precision by design. The score says: trusted on events,
  approximate on their exact edges, ungraded in the middle.
- **first_loop** is the short-form blind spot as a number: boundary
  recall zero. The detector found no boundary at the composed 6.86s
  change. This row is the regression test for the short-form mode
  whenever it gets built.
