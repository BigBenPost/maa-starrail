# Workflow for a change

## Define a verifiable goal

Select a stable TODO ID and record trigger, expected/actual behavior and verification. For example, test whether a product enters a slot after a specific prompt, rather than debugging an entire clear initially. This is a decomposition example, not an established game rule.

Separate observation, inference and unknowns. Old reports, model replies and predicted scores are leads. Only traceable current evidence can establish facts.

## Choose the responsible layer

| Change | Owner | Minimum checks |
|---|---|---|
| Menus/prompts/loading/transitions | Pipeline | References/parameters, positive/negative images, before/after states |
| Icons/text/ROI/thresholds | Observation/resources | Target match, similar negatives, boxes/rejection |
| Orders/inventory/production choices | Domain/decision Custom | Pure counterexamples, intents, confirmed updates/invariants |
| Parsing/connection/resources | Host/MAA adapter | Actual SDK, partial failures, cancellation/cleanup |
| Stop/deadline/handoff/recovery | Lifecycle | Native stop semantics, races, quarantine/recovery negatives |
| Docs/TODO | Documentation | CMD-01; also CMD-02 when changing the checker |

Do not change capture, several ROIs, timing, recipes and scheduling together to fix one recognition error. Necessary cross-layer changes need dependencies and separate checks that identify the effective fix.

## Preserve evidence and implement

For reproducible failures, prepare the smallest failing case before editing. Retain raw image metadata and crop/threshold provenance. Cancellation/error tests need real negative behavior, not always-successful Jobs.

Without real images, formats/interfaces/synthetic contracts may be developed but cannot establish actual recognition. Accepted input requires a [field experiment](field-validation.md).

Respect pinned SDK, coordinates and callback contracts. Run affected checks and expand to callers of shared components. After passing, repeat/broaden only for new changes, failures or unresolved concerns. Record executable commands, versions and results, with reasons for unrun items. Separate framework/domain/Windows evidence; skips are not passes.

## Bounded field experiments

Define one hypothesis, start state, actions, stop conditions and attempt budget. Default maximum: three attempts, stopping after two failures at the same unconfirmed transition without new evidence. Adjust only before the experiment with a recorded reason. Then use [offline diagnosis](debugging.md).

Each attempt should add evidence or rule out a hypothesis. Changing sleeps, repeating clicks, extending timeouts or rewriting completion labels does not itself fix the cause.

## Update status and deliver

Distinguish design, implementation, offline validation, device validation and business completion. Check TODO rows only for their own conditions; later gates remain open. Record first failure, fix, regression and limits, then follow [review/delivery](review-delivery.md).

This workflow is a working method, not a new approval gate. Continue independent authorized work while marking evidence-dependent tasks blocked. Never fill the gap with guesses or unverified macros. The cancelled gameplay backlog requires explicit resumption before runtime work.
