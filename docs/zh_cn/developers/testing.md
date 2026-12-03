# Tests, image samples and validation scope

Choose checks by affected layer using [verification](../../verification.md). Historical log counts do not replace runnable tests.

CMD-01/02 in the [command inventory](getting-started.md) use only the standard library, without desktop/MAA. They check task dependencies, documentation boundaries and tooling, not runtime/recognition/device success.

Frozen SDK/resource/domain/image checks are also listed. Explicitly download/verify OCR models; missing mandatory images/models fail. Test input targets a memory controller, never the desktop. A platform-negative case may skip where inapplicable on Windows; that is not input acceptance. A documented command is not proof it exists or passed.

| Change | Required evidence | Typical negatives |
|---|---|---|
| SDK/resources/jobs | Pinned real library, memory Controller/resource tests | Connect/load failure, timeout, missing registration, stop returning success |
| Pipeline | Native traversal and actual images | Wrong priority/error parent, DirectHit masking, recovery leaf false success |
| ROI/templates/thresholds | Real images and box assertions | Similar buttons, absent/selected/unselected/occluded target, wrong dimensions |
| Decisions | Pure observations/state tests | Unknown facts, shortages, full slot, departing customer, expired intent |
| Stop/recovery | Deadline/race/release/quarantine tests | Held-input cancel, late result, old checkpoint, cross-UID, budget reset |
| Controller/actions | Windows evidence | Privilege/window/focus errors, discarded input, ongoing animation |
| Docs/tools | CMD-01; CMD-02 for tool changes | Broken/parent links, TODO cycles, private imports, relocation failures |

## Images

Record source run, game/resource version, client dimensions, coordinate space, scene, capture method and expectation. Originals stay ignored; public templates/samples contain reviewed crops/descriptions without private paths.

Each node family needs real positives and confusing negatives; add box assertions where target location matters. Cover normal/selected/disabled/transition/occlusion/absence. Repeated crops of one image are not independent coverage.

Separate calibration and held-out validation samples when tuning thresholds. Report false positives/negatives by scenario/sample, not just one accuracy number. Missing images/expectations/resources fail that item instead of silently skipping it as success.

Default tests have no system-input side effects. Synthetic controllers record/reject unexpected input; real Windows tests require explicit opt-in, correct targets and stop prerequisites. CI never starts games, switches accounts or uses personal credentials.

On failure find the first incorrect observation/state. Add a focused regression preventing recurrence, not tests mirroring internal call counts. Repeat passed checks only for new changes/failures/unresolved concerns; unrelated test volume cannot replace field evidence.
