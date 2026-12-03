# K: Kitchen domain and action intents

> **Cancelled on 2026-11-22 at the user’s request.** All unfinished/optional tasks remain cancelled. Original IDs, checks, dependencies and historical evidence are preserved; unchecked rows are not an active queue. Resumption needs an explicit new request. English editorial update: 2026-12-03; no acceptance status changed.

| Status | ID | Work and completion evidence | Dependencies |
|---|---|---|---|
| [ ] | K-01 | Define orders, recipes, inventory, stations, slots and revenue from actual rules, with explicit unknown values | D-09, D-10, O-08, O-09 |
| [ ] | K-02 | Define current/confirmed state updates; clicks alone never increase inventory or remove orders | K-01, D-04 |
| [ ] | K-03 | Pure decision returns one intent with preconditions/expected change, without capture/SDK/sleep/file effects | K-02, D-09 |
| [ ] | K-04 | Match orders to products; customer changes, stale orders and mismatches cannot trigger delivery | K-03, O-08 |
| [ ] | K-05 | Implement one actual recipe with ingredients and observable acceptance/completion for each step | K-03, O-09, D-10 |
| [ ] | K-06 | Restock only confirmed shortages; verify restock-mode switching and refill separately | K-05, O-09 |
| [ ] | K-07 | Handle producing, ready, full and no-action states; Idle is neither completion nor repeated clicking | K-05, K-06 |
| [ ] | K-08 | Thin intent-to-native-action/short-Custom mapping with bounded waits, stop and release tests | K-04, K-07, H-08, S-05 |
| [ ] | K-09 | Reobserve unknown acceptance and invalidate intents; never automatically repeat potentially accepted delivery/upgrade | K-08, O-12, T-06 |
| [ ] | K-10 | Confirm single_delivery only with matching order, delivery change and actual revenue together | K-09, O-10, D-10 |
| [ ] | K-11 | After accepted meal, extend customer selection by actual rules, not fixed customer IDs; retain rationale | K-10, W-07 |
| [ ] | K-12 | Operating-time/score strategy; expiry, departure and wrong orders cannot produce false completion | K-11, O-07, O-10 |
| [ ] | K-13 | Measure whether one-phase persistent Custom is needed; if so prove deadline, exits and stop response | K-12, O-14, T-10 |
| [ ] | K-14 | Confirm first-stage strategy needs no generic optimizer; document extension points/unsupported cases without premature generalization | K-13, W-08 |
| [x] | K-15 | Prepared-item single_delivery slice: pure intents, before/after confirmation, bounded no-retry behavior and offline counterexamples pass; real delivery remains W-07 | D-09, H-04, S-01, T-03, O-15 |
