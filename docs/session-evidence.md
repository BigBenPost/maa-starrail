# Sessions, control ownership and business evidence

## Task, run and attempt

`task_id` identifies one delegated user goal; `run_id` one process execution; `attempt_id` one operating attempt. Recovery creates a new run_id referencing the original task/checkpoint and never resets its total budget. Record MAA Tasker IDs separately from application task_id.

Configuration includes goal kind, test UID, allowed scenes, total deadline and permitted actions. Initial goals are `single_delivery`, `round_pass` and `equipment_upgrade`, not an ambiguous “activity success”.

## Results

| Result | Required meaning |
|---|---|
| Succeeded | Current goal’s terminal evidence passes; no cancellation, timeout or uncertain release before commit |
| Blocked | Resources, privileges, window, account or necessary facts missing before business execution |
| NeedsAgent | Stopped and released; unsupported state or unknown critical fact; goal incomplete |
| Failed | Confirmed unmet goal or known unrecoverable error, with stop/release resolved |
| Cancelled | F8, STOP or explicit cancellation latched before result commit; stop/release confirmed |
| TimedOut | Original task deadline exhausted and execution stopped; recovery cannot refresh it |
| Quarantined | Work or release cannot be confirmed; retain isolation, forbid further input/handoff |

Commit a terminal result once; late events cannot rewrite it. Before commit, resolve uncertain release, cancellation and deadline before goal evidence. Framework Succeeded is not a business verdict. Include reason_code, last confirmed phase, original error and evidence references.

Distinguish UserCancel, BudgetExpired, GoalReached, UnknownState, Fault and Handoff. Normal goal cleanup may call SDK stop without latching user cancellation. User cancellation during cleanup before commit still wins. A post_stop call alone does not reveal the business reason.

## Observations and intents

- Observation: frame_id, monotonic capture time, persistent UTC, target identity, client dimensions, coordinate space and facts with confidence/unknown reasons.
- Intent: ID, source frame_id, preconditions, action/target, expected change, latest execution time, budget cost and retry eligibility/preconditions.
- ActionResult: not submitted, submitted, framework complete, game confirmed or failed. Only confirmed business changes update orders, inventory or revenue.
- Evidence: actual frame/ROI/value, calibration resource version, associated Tasker/node/reco/action IDs and timestamps. Mark inference separately from observation.

Before execution, confirm target window, phase and observation validity. If input was submitted but acceptance is unknown, reobserve instead of repeating a potentially consequential action.

## Ownership and stopping

Acquire all configured control leases before connecting/input. Standalone mode owns leasing/quarantine; selected Workspace mode also requires its shared protocol and never bypasses a missing adapter. Only the bound controller writes input. Observation follows session state too, without a second capture/input fallback chain.

`Running → Stopping → Released` is required for NeedsAgent or recovery. A stop timeout yields Quarantined. Exiting Python, deleting a lock or killing an unknown process does not prove release.

Recovery follows `Released → Reacquiring → Reobserving → Running`. Recheck UID, window identity, resources and original budget; never continue an old phase blindly. STOP does not automatically clear, and ordinary resume cannot restart a cancelled task.

## Time and crash recovery

Use monotonic time within a process. Across processes retain absolute task expiry and consumed budget; never interpret an old monotonic value as the new process clock. Clock anomalies/inconsistency cannot extend the task. Handoff waiting still consumes the original deadline.

Record the game timer separately. Stopping automation does not pause gameplay; an interrupted operating phase normally ends the attempt and requires a newly verified restart page. Do not wait for a model while the timer runs and then replay old actions.

Write checkpoints/results atomically with format version and parent task linkage. Never recover across UIDs. After restart confirm no remaining writer or quarantine; an old session.json alone is insufficient.

## Retention

Ignored run evidence lives at `artifacts/runs/<task_id>/<run_id>/`; raw samples at `artifacts/samples/`. Use distinct run directories, never delete prior PNGs or assign results through latest. Save images at key transitions, anomalies and selected samples; keep necessary metadata/timings in hot loops.

Commit only reviewed cropped templates, sanitized sample descriptions and conclusions. Raw UID screenshots, complete logs, model weights and credentials remain outside Git. Reports must identify evidence and preserve failed attempts.

Resolve the data root from explicit configuration, project artifacts or user-data directories, not Workspace’s .agents. Portable results use logical references/source metadata instead of another machine’s absolute screenshot paths. [Development experiments](zh_cn/developers/templates/experiment.md) are distinct from business success.
