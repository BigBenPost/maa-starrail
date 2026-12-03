# Review and delivery

A change needs an identified TODO/defect, actual implementation, relevant validation, evidence location and remaining limits. Design, implementation, offline validation, field validation and business completion are separate claims.

| Claim | Minimum evidence |
|---|---|
| Design/docs updated | Specification, task relationships, counterexamples and static checks |
| Implemented | Actual call/error paths, not placeholder success |
| Offline checks passed | Executed native/domain/image results, with skips explained |
| Device validation passed | Windows input/results for the corresponding version and correct target |
| Activity goal complete | Current explicit goal’s terminal evidence and stop/release conclusion |

Where no executor exists, deliver only design/tooling; a handbook does not prove mature runtime behavior. Where experimental code exists, its presence alone does not raise its acceptance level.

## Review questions

- Which trigger is fixed, why this layer, and is there unrelated expansion or copied legacy code?
- Are pinned native versions, Context overrides, coordinates and callback lifetimes checked?
- What happens on failure, unknown, cancel, timeout or uncertain release? Can Framework success conceal them?
- Does a focused regression prevent recurrence? Are image accuracy, box location and input acceptance verified separately?
- Does core depend on a model, parent/private path, global environment or external Git metadata?
- Does gate evidence belong to this version/task and a complete attempt?

Record findings and resolutions, not merely “reviewed”. Routine review/fixes continue within authorization without new step-by-step approvals.

## Commits and handoff

Follow repository branch/commit policy. Stage named reviewed paths, excluding credentials, raw account images/logs/weights/runtime files. Push only when explicitly authorized and never bypass hooks. Standalone instructions must remain self-contained.

Model/SDK/resource/control changes require version updates and relevant regressions. Do not switch to latest after field failure and reuse prior acceptance. Describe final behavior and actual checks without inflated experimental claims.

Handoff includes goal/scope, last confirmed phase, timestamped current scene/evidence, versions, attempts, first failed transition, remaining explanations, cancellation/release and next minimal experiment. Yesterday’s “current screen” is not today’s fact. Keep originals local and commit sanitized conclusions/reproducible public configuration. Missing field access remains a limit, never a checked acceptance item.
