# Scope, requirements and completion gates

## Product boundary

A supervised local Windows executor for Star Rail tutorials/activities. An external agent investigates unknown rules, develops strategy and reviews evidence; known behavior runs in a local loop. MaaFramework supplies capture, recognition, input and Pipeline execution, not a general gameplay solver.

The initial scope is one logged-in, unlocked interactive desktop, one bound game window, a raw 1920×1080 client area and test account 4. Validate that coordinate contract in read-only preflight. Any change must update capture, ROI, templates, Custom and input together, never through partial scaling. Account 4 is an acceptance configuration, not a built-in account: UID, paths and model directories come from configuration.

## Standalone contract

This repository owns code, resources, tools, tests and required documentation. A clean checkout must not need Workspace, its Git metadata/private reports, or adjacent game utilities.

Standalone mode owns leasing, cancellation, quarantine and evidence. Explicit Workspace mode must additionally satisfy the existing M7A/gdesk exclusion protocol; a missing adapter permits only no-input inspection, never silent fallback. Do not implement adapters by importing parent source. The project can execute supported known behavior or return evidence-bearing NeedsAgent without agy/gdesk or an online model. See [standalone boundaries](zh_cn/developers/standalone-repository.md).

## Acceptance gates

| Gate | Goal | Required evidence |
|---|---|---|
| G0 | Contracts ready for implementation | Reviewed requirements, ownership, end reasons, cancellation priority, state diagram and counterexamples; numbered unknown rules |
| G1 | Minimal native host/resources | Frozen environment, actual SDK contracts, resource checks and memory-controller tests without desktop input |
| G2 | Read-only connection to correct target | Process/window/privilege checks, fresh clear frame, raw dimensions, actual UID and rejection of invalid targets |
| G3 | One correct delivery | Current-run order, ingredients, production/product, matching delivery and revenue change |
| G4 | Passing round and upgrade | Actual settlement, three complete repeated runs and before/after upgrade evidence; retain failures |
| G5 | Recoverable deliverable for one activity | Stop/error/unknown negatives, calibrated resources, versions and operating docs; claims limited to verified scope |

All activity rewards are a separate later goal. A first stage, settlement or upgrade does not prove them. Additional accounts, stages and recipes each need acceptance after G4; matching resolution alone is insufficient.

## Required behavior

- Require an explicit target/test UID. No business input when the screen mismatches, capture fails, a critical fact is unknown or privileges are insufficient.
- Each action has current preconditions and an observable expected change. Record input completion separately from game acceptance.
- Handle known states locally within the game timer. Unknown states end the attempt with evidence/handoff; the game is not assumed paused.
- Maintain one input owner, observable cancellation/deadlines and quarantine for uncertain release. Never run competing executors.
- Recovery observes the current page and retains original budget/history; never replay old phases or coordinates.
- Tie each completion claim to an explicit goal and current-run evidence. Distinguish unknown, blocked, failed, cancelled, timed out and successful outcomes.

## Out of scope

Daily orchestration, automatic login/account switching, game launch/exit, shutdown, notifications, background input, multiple windows/platforms, generic navigation/game engines, full GUI, Go/C++ service deployment and automatic model wake-up. External gdesk takeover does not become a second core input channel.

## Facts still requiring evidence

Official activity name/version, starting page, pause behavior, tutorial steps, recipes/keys, production completion, inventory/slots, customer orders/patience, timer, score/pass threshold, settlement and upgrade entry. Old numbers/coordinates are hypotheses; use material collected for `D-07`, `O-01` and `W-01`.
