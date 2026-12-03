# S: Lifecycle, ownership and evidence

> **Cancelled on 2026-11-22 at the user’s request.** All unfinished/optional tasks remain cancelled. Original IDs, checks, dependencies and historical evidence are preserved; unchecked rows are not an active queue. Resumption needs an explicit new request. English editorial update: 2026-12-03; no acceptance status changed.

| Status | ID | Work and completion evidence | Dependencies |
|---|---|---|---|
| [x] | S-01 | Budget uses monotonic total deadline and cancellation latch before terminal result; cross-process recovery unimplemented, S-12 remains open | D-04, D-08, D-09 |
| [ ] | S-02 | Define standalone lease/quarantine and optional Workspace exclusion, lock order and lost-contact behavior; core independent of adapter | D-03, D-09 |
| [ ] | S-03 | One Stopping entry distinguishing user cancel, goal cleanup, deadline, unknown and fault; preserve reason without duplicate cleanup | S-01, H-10 |
| [ ] | S-04 | Bound confirmation of Tasker/controller pending jobs and stop; prohibit callback self-wait deadlocks | S-03, H-09 |
| [ ] | S-05 | Finally release held input and failure paths; cancellation during hold/drag must be verifiable | S-04, H-04 |
| [ ] | S-06 | Persist Quarantined and retain exclusion when release is unknown; never clear lock/continue automatically | S-05, H-05 |
| [ ] | S-07 | NeedsAgent stop/release/evidence/handoff; never automatically wake agy | S-06, H-13 |
| [ ] | S-08 | Recovery rechecks target, UID, resources, quarantine and fresh frame; STOP remains latched, old actions/observations never replay | S-07, H-11 |
| [ ] | S-09 | Goal result/reason model, single terminal commit and priority; unknown/recovery leaves are not success | S-01, S-04, D-04 |
| [ ] | S-10 | Versioned journal events/evidence references; separate app/MAA IDs and prevent late events crossing runs | D-04, D-09 |
| [ ] | S-11 | Atomic checkpoints/results and separate run paths; startup/write failure has an explicit result | S-09, S-10 |
| [ ] | S-12 | Cross-process budget: monotonic timing, absolute expiry, consumed budget and clock anomalies; resume never refreshes it | S-08, S-11 |
| [ ] | S-13 | Crash/disconnect/remaining-worker recovery verifies no writer or held input before reobservation | S-06, S-11, S-12 |
| [ ] | S-14 | Ensure evidence sampling/writes do not block critical loops; enforce raw image/log retention | S-10, S-11, O-14 |
