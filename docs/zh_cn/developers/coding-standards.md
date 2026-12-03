# Coding standards

Follow [architecture](../../architecture.md): host lifecycle, Pipeline UI transitions, pure domain decisions and minimal Custom adapters. Build the current activity’s smallest requirement; do not add speculative schedulers, plugins, Go/C++ services or empty modules.

A change must identify its trigger and resulting behavior. Comment non-obvious constraints/tradeoffs; keep history in records. Preserve actual errors instead of broad catches returning success.

## MAA

- Check signatures/results against the pinned binding, not positional examples from another language. Prefer native actions.
- Check every job’s completion/result with bounded, cancellable waits. Never wait inside a callback for a newly queued task on the same Tasker.
- Recognition sends no input. Composite observations share a fresh frame; unknown, non-match and service failure remain distinct.
- Revalidate after UI changes; one observation cannot authorize an opaque cross-screen macro.
- Distinguish task-local Context overrides from shared Resource overrides. Pass dynamic parameters in the task, not by rewriting disk config per action.
- Store stop intent, goal evidence and release independently. Framework Succeeded does not determine the business result.

## Time, retries and input

Observe animation/network readiness. For stability checks choose an appropriate ROI; an entire screen containing timers/animation is usually unsuitable. Press durations require evidence; never promise instant recipes.

Retry only after confirming the prior action did not take effect and repetition cannot add side effects. Otherwise reobserve and return unknown. Bounded retries still must not conceal the first recognition error. Held input requires finally release; uncertain release quarantines instead of switching executors.

## Data and boundaries

Record provenance, unknowns and confirmation level in pure data. Phase names, action counts, template hits, scores and goals are not interchangeable. Resolve paths from the project, packaged resources or explicit configuration, independent of cwd/parent repos.

Do not inject sys.path, import Workspace-private modules or discover adjacent installations implicitly. Optional integrations use owned interfaces/explicit protocols; core cannot depend on one integration. Personal UIDs, machine paths, caches, logs and screenshots are not publishable defaults.

A reviewer must be able to identify why input is allowed, how acceptance is observed, who owns control after error/cancellation, which regression covers the change and whether dependencies remain valid outside Workspace. Cite code, samples or results, not model confidence.
