# P: Resources and Pipeline

> **Cancelled on 2026-11-22 at the user’s request.** All unfinished/optional tasks remain cancelled. Original IDs, checks, dependencies and historical evidence are preserved; unchecked rows are not an active queue. Resumption needs an explicit new request. English editorial update: 2026-12-03; no acceptance status changed.

| Status | ID | Work and completion evidence | Dependencies |
|---|---|---|---|
| [x] | P-01 | Packaged assets/resource plus explicitly verified external model bundle; models load first, no overlay/parent dependency | D-02, D-09, H-01 |
| [x] | P-02 | Native-loadable bundle, defaults and calibrated nodes; visual provenance/ROI in provenance.json | P-01 |
| [ ] | P-03 | Integrate native loading and suitable schema/checker for recursive JSONC, NodeAttr, JumpBack, composite recognition and Custom references | H-07, P-02 |
| [ ] | P-04 | Explicit phase entries/business exits separating goal, unknown, error recovery and cancellation | D-04, D-09, P-03 |
| [ ] | P-05 | Small set of activity scene recognizers with positive/negative samples before navigation; no ESC exploration on unknown scenes | P-04, O-04 |
| [ ] | P-06 | Bounded loading/modal handling with verified return to target; recovery preserves original failure | P-05, O-05 |
| [ ] | P-07 | Single-step tutorial nodes based on actual prompts, each with next-prompt/resource-change evidence | D-07, P-06, O-06 |
| [ ] | P-08 | Recognize tutorial end/preparation; start only with satisfied conditions; never confuse tutorial and operation | P-07, O-06, O-07 |
| [ ] | P-09 | Integrate composite kitchen observation and decision Custom with explicit next priority, idle and exits | P-08, O-12, K-03 |
| [ ] | P-10 | Integrate verified recipe actions with preconditions, readiness, result checks and deadlines | P-09, K-08 |
| [ ] | P-11 | Recognize actual settlement, score and pass; settlement button is not passing and an ordinary leaf cannot imply success | D-10, P-04, O-10 |
| [ ] | P-12 | Upgrade entry, selected action and effect confirmation; unknown cost/goal returns a checkpoint | D-10, P-11, O-11 |
| [ ] | P-13 | Review termination/errors/JumpBack on all reachable paths; DirectHit cannot hide real states, max_hit cannot conceal loops | P-06, P-10, P-11, P-12, T-02 |
| [ ] | P-14 | Minimal Project Interface for resource tools; verify overrides/coordinates without prematurely adding a full GUI | P-03, P-13, H-13 |
