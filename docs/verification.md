# Verification strategy and evidence

Use the [test guide](zh_cn/developers/testing.md), [debugging guide](zh_cn/developers/debugging.md), [field guide](zh_cn/developers/field-validation.md) and current [command inventory](zh_cn/developers/getting-started.md). Proposed entrypoints are not existing capabilities.

| Layer | Material | Establishes | Does not establish |
|---|---|---|---|
| Static design/resources | Requirements, task graph, schema, native bundle loading | References, parameters, exits and parseability | Image accuracy, accepted input or completion |
| Native SDK contracts | Locked SDK, memory Controller, synthetic images | next/on_error/Context/stop/frame reuse semantics | Windows privilege, rendering or actual buttons |
| Pure domain | Explicit observations and expected intents | Inventory/orders/intents/unknowns/result priority | Real recognition quality or input timing |
| Image regression | Real crops and similar negatives | ROI/boxes/confidence/rejection on those samples | Next-frame behavior or action success |
| Fault/recovery | Delays, failures, ordering, cancellation, crashes, old checkpoints | No false success/blind replay/budget reset; ownership handling | Absolute safety outside covered cases |
| Real Windows | Correct account, fresh frames, action timeline | Accepted input, delivery revenue, settlement and upgrades | Other accounts/versions/stages or background mode |

The archived 39 passed / 1 skipped result belongs only to the old baseline. Eight native semantics tests are historical evidence; this repository must independently port, remove legacy runtime dependencies and rerun them before making new claims.

## Required counterexamples

- SDK stop or error-recovery leaf returns Succeeded; ordinary leaf ends without goal evidence.
- Cancellation before result commit or while input is held; delayed stop; uncertain release; pending controller jobs.
- Stale frame, wrong UID, reused window/PID, changed client area/focus, black/frozen frame, shifted ROI or recognition-service error.
- Missing ingredients, busy production, full output slot, departing customer, wrong order, expired timer or submitted-but-unconfirmed input.
- Old session/resource version, expired task, cross-UID recovery, clock anomaly or surviving crash lock/quarantine.

Each case specifies business result, input eligibility, release and retained evidence. Always-successful mocks are insufficient.

## Performance

Measure capture, each ROI, decision, queueing, input, game waits, evidence writes and end-to-end latency separately, including distributions/worst values. Derive budgets from actual game tolerances. Outer interval is not recognition frequency; a 100 ms press is not full-loop latency. Identify what a wait synchronizes before removing it.

## Gates and records

G1 permits no-desktop tests; G2 verifies the target read-only. First input requires test account 4, a clear current screen, known before/after conditions and stop guarantees. G3 tests one production/delivery loop at a time. G4 retains three complete attempts with scores/failures before upgrade verification; three partial successes cannot be combined into one complete success.

Record command, commit/resource/model versions, control method, account alias, dimensions, goal, expected/actual results and evidence location. Missing screenshots keep image/Windows acceptance open. Technical gates do not add item-by-item approval, but missing evidence cannot be guessed.
