# D: Design and actual requirements

> **Cancelled on 2026-11-22 at the user’s request.** All unfinished/optional tasks remain cancelled. Original IDs, checks, dependencies and historical evidence are preserved; unchecked rows are not an active queue. Resumption needs an explicit new request. English editorial update: 2026-12-03; no acceptance status changed.

| Status | ID | Work and completion evidence | Dependencies |
|---|---|---|---|
| [x] | D-01 | Define scope, first goal and non-goals; requirements.md draft separates daily automation from activities | — |
| [x] | D-02 | Pin MaaEnd / MAA sources and adoption boundaries; upstream-decisions.md and source review provide evidence | — |
| [x] | D-03 | Define host, adapter, Pipeline, Custom, domain and journal responsibilities/dependency direction | D-01, D-02 |
| [x] | D-04 | Define business results, goal evidence, cancellation/quarantine priority and task/run/attempt IDs | D-01, D-03 |
| [x] | D-05 | Choose raw 1920×1080 client coordinates and list every consumer that must change together | D-01, D-02 |
| [x] | D-06 | Define staged gates and validation layers, separating archived tests from new-project acceptance | D-01, D-04 |
| [x] | D-07 | Rules/unknowns in docs/pilot.md; original source hashes and reviewed samples recorded; client version and successful result unavailable | D-01 |
| [x] | D-08 | Counterexamples in docs/pilot.md; native recovery/stop success and cancellation/deadline/release priority have regressions | D-04 |
| [x] | D-09 | Minimal interfaces implemented in domain/lifecycle/native/pilot and docs/pilot.md; complete recovery remains in S tasks | D-03, D-04, D-05, D-08 |
| [ ] | D-10 | Calibrate exact meal/settlement/upgrade goals from actual rules; do not inherit historical 185/400/495 values | D-07, D-04 |
| [x] | D-11 | Design counterexamples/limits in docs/pilot.md: empty slots, modals, full trays, customers, old observations and crashes are rejected or explicitly unverified | D-06, D-08, D-09 |
| [ ] | D-12 | Consolidate first implementation baseline: decided ADRs, unknowns, acceptance goals and eligible tasks, preserving revisions | D-09, D-10, D-11 |
| [x] | D-13 | Own developer handbook for changes/debugging/tests/device/delivery and experiment/node/bug templates with explicit command status | D-03, D-04, D-06 |
| [x] | D-14 | Define standalone boundaries: core owns required capabilities; Workspace/agy optional; docs/tools independent of parent repository | D-01, D-03 |
