# maa-starrail development boundaries

> **Gameplay development backlog cancelled on 2026-11-22 at the user’s request.** Unfinished development, device acceptance, releases and extensions remain stopped. Historical next steps are evidence, not an execution queue. The current cross-repository task authorizes documentation/harness maintenance only; resuming gameplay requires an explicit new request.

These instructions apply to the whole standalone repository. Read the [developer handbook](docs/zh_cn/developers/README.md) before changing it. The historical `zh_cn` path is retained for link/tool compatibility; its operational instructions are now English.

A single-delivery pilot and experimental `run-round-1-1` command exist, with offline regressions. Neither command exposure nor SDK success establishes Windows input, actual delivery, full-round or upgrade acceptance. See [pilot evidence](docs/pilot.md).

- This repository owns its design, source and development tools. Do not import the archived prototype or treat old coordinates/completion claims as calibration.
- Track stable TODO IDs, dependencies, commands and evidence. Distinguish unimplemented, unknown and blocked. Technical evidence governs completion; do not add step-by-step user approvals.
- Daily M7A and this activity are independent. Historical first-device acceptance targets test account 4, verified by visible UID; do not switch accounts or connect the daily orchestrator automatically.
- The host owns lifecycle/control; Pipeline advances known UI states; Custom handles specific hard cases. Recognition callbacks never send input. All input uses the bound MAA controller.
- Keep one coordinate contract. Establish rules, ROI, animation timing, recipes and rewards from actual evidence.
- Framework Job success is not business completion. Evaluate cancellation, deadlines, recovery, target evidence and release independently. Unknown never becomes success.
- Reproduce dependencies/resources/models without legacy folders or an unknown local MaaEnd installation. Use frozen uv environments; standard-library development tools use `uv run --no-project`.
- Core code, resources, tests and required docs cannot depend on parent directories, Workspace modules or sys.path injection. Workspace/agy/gdesk integrations are explicitly optional. A selected integration’s failure blocks input; it never silently falls back to standalone mode.
- Each experiment tests one hypothesis. Preserve evidence before editing. Stop repeated identical failures without new evidence and follow the debugging guide. Unrun, blocked or failed checks are never reported as passing.
- Stage reviewed named paths only. Push only with explicit user authorization; never bypass hooks. Development checks do not establish image or real-device acceptance.
- Keep raw account screenshots, logs, weights, credentials and runtime files ignored. Commit only reviewed resources and sanitized evidence. Cached or last-known images cannot stand in for the current run.
- Write maintained instructions in English. Preserve Chinese UI/OCR labels, source quotations and requested Chinese outputs. Existing historical evidence retains its date/status; do not rewrite old claims as current acceptance.
