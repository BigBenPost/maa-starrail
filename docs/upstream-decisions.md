# Pinned sources and design decisions

| Source | Pinned version | Use |
|---|---|---|
| [MaaEnd](https://github.com/MaaEnd/MaaEnd/tree/69f983bafd6a405e6bdff70bed1325f0e175e7da) | `69f983bafd6a405e6bdff70bed1325f0e175e7da` | Entrypoints, tasks, resources, Pipeline, Custom, state and tests |
| [MaaFramework](https://github.com/MaaXYZ/MaaFramework/tree/ea944bd7b75f649851dc4807295966b3676bc821) | v5.16.1 / `ea944bd7b75f649851dc4807295966b3676bc821` | Native API/protocol baseline, independently locked and verified by this uv project |
| [MaaEnd developer guide](https://github.com/MaaEnd/MaaEnd/tree/69f983bafd6a405e6bdff70bed1325f0e175e7da/docs/zh_cn/developers) | Same commit | Development/debugging, positive/negative images and component boundaries |
| [MaaEnd restaurant decisions](https://github.com/MaaEnd/MaaEnd/blob/69f983bafd6a405e6bdff70bed1325f0e175e7da/agent/go-service/restaurant/restaurant.go) | Same commit | Composite observations, pure decisions, queues/caches and reuse limits |
| [Native Pipeline implementation](https://github.com/MaaXYZ/MaaFramework/blob/ea944bd7b75f649851dc4807295966b3676bc821/source/MaaFramework/Task/PipelineTask.cpp) | v5.16.1 | Entry, branches, recovery and stop semantics |

A local MaaEnd installation is not version truth. Upstream latest resolution does not authorize dependency drift here. Review library/resource licenses separately; architectural inspiration is not code reuse, and actual reuse needs provenance/licensing.

| ID | Decision | Reason / revisit condition |
|---|---|---|
| ADR-01 | One Python host, in-process Custom | Officially supported and smaller deployment; reconsider AgentServer for demonstrated GUI/cross-language performance needs |
| ADR-02 | Pipeline for ordinary UI flows | Reuse recognition/state progression; bounded Custom may cover a measured real-time phase |
| ADR-03 | Windows foreground, raw 1920×1080 client area | One initial coordinate contract; failed preflight requires coherent revision, never partial scaling |
| ADR-04 | Test account 4 and one minimal activity loop | Limit unknowns; expand only after actual acceptance |
| ADR-05 | Business evidence and end reason determine completion | SDK stop/recovery can succeed without product success |
| ADR-06 | Owned core lease, explicit optional Workspace adapter | Standalone operation without weakening selected-environment exclusion; no parent imports |
| ADR-07 | Historical design-only stage; superseded by H-01 and pilot implementation | Originally prohibited uncalibrated placeholders being presented as automation. Runtime code now exists; [pilot](pilot.md) defines its evidence limits |
| ADR-08 | Self-contained standalone repository | Source/resources/tests/tools/required docs travel together; separation from Workspace is now complete |

## Open decisions

1. Confirm activity scenes, pause behavior, recipes, ingredients, scores and target text from actual images, not every old claim.
2. Validate FramePool/other capture freshness/clarity, Seize acceptance and privileges on-device.
3. Express CLI-equivalent controller/coordinates in minimal PI before adding a general GUI.
4. Measure required frame rate, slowest recognition path and need for persistent Custom; do not promise millisecond performance first.
5. Define standalone lease, optional Workspace protocol, user-data paths and quarantine recovery without host-source imports.

These map to TODOs and evidence, not additional abstractions. Their gameplay backlog remains cancelled. Editorial reconciliation on 2026-12-03 changes status descriptions only, not historical acceptance.
