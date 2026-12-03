# Historical implementation roadmap

> **Cancelled on 2026-11-22 at the user’s request.** All unfinished/optional tasks remain cancelled. Stable IDs, checks, dependencies and evidence are retained; unchecked rows do not form an active queue. Resumption requires an explicit new request. English editorial update: 2026-12-03; no task check state changed.

A checked row certifies only its own artifact/evidence, not a whole phase or activity. Keep IDs stable; new tasks get new IDs rather than renamed scope. Each implementation record includes ID, paths, dependencies, commands, actual results, evidence and remaining issues. Technical gates are not per-step user approvals; mocks cannot close tasks requiring images, privileges or game results.

See the [developer handbook](../docs/zh_cn/developers/README.md). Runnable documentation checks, runtime implementation and device acceptance remain separate.

| Phase | Workstream | Primary deliverable |
|---|---|---|
| 0 | [Design D](00-design.md) | Contracts, states, counterexamples, actual rules |
| 1 | [Host H](01-host.md) | uv/config/resources/controller/Tasker/read-only preflight |
| 2 | [Pipeline P](02-pipeline.md) | Validatable resources and recognition/action chains |
| 3 | [Observation O](03-observation.md) | Same-frame facts, rejection and calibration |
| 4 | [Kitchen K](04-kitchen.md) | Testable meal intents and business results |
| 5 | [Lifecycle S](05-lifecycle.md) | Ownership, cancellation, deadlines, quarantine/recovery |
| 6 | [Validation T](06-validation.md) | Native/domain/image/fault tests |
| 7 | [Windows W](07-windows.md) | Read-only, one action, meal, round and upgrade evidence |
| 8 | [Delivery R](08-delivery.md) | Versions, scope, operation and reproducible handoff |

## Gates

- **G0:** D-01 through D-06, D-08, D-09 and D-11 have artifacts; list unknown rules separately and never guess coordinates. The historical design-only claim is superseded by the checked interface/counterexample rows, but complete actual rules remain unresolved.
- **G1:** Frozen minimal host/resources/memory-controller contracts, no desktop connection. H/P/T can interleave once their own dependencies pass.
- **G2:** W-02 proves target account/window/fresh frame, with stop/lease negatives before supervised W-03 input.
- **G3:** W-07 proves one correct delivery and revenue; production alone is insufficient.
- **G4:** W-10 proves complete repeated runs and W-11 upgrade. Only then extend stages/recipes/accounts.
- **G5:** Complete verification/delivery records; claims cover only accepted scope.

K-15 and related offline tests implement the first meal slice; see [pilot](../docs/pilot.md). D-07 records real material and D-08/D-09 minimal counterexamples/interfaces. Experimental round code also exists, but later operational claims lack a reconciled versioned acceptance package in this checkout. No O/H/P/S phase is closed merely because a slice exists. W-02/W-03/W-07 and later gates remain unchecked; do not restore the legacy CLI/kitchen loop or resume the cancelled queue.
