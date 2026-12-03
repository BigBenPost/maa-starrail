# R: Reproducible delivery and later scope

> **Cancelled on 2026-11-22 at the user’s request.** All unfinished/optional tasks remain cancelled. Original IDs, checks, dependencies and historical evidence are preserved; unchecked rows are not an active queue. Resumption needs an explicit new request. English editorial update: 2026-12-03; no acceptance status changed.

| Status | ID | Work and completion evidence | Dependencies |
|---|---|---|---|
| [ ] | R-01 | Reconcile ADRs/implementation, deviations, rationale and unimplemented items | D-12, H-14, P-14 |
| [ ] | R-02 | Pin code/dependency/resource/model sources/digests, independent of unknown local MaaEnd contents | H-02, H-07, W-12 |
| [ ] | R-03 | Provide version-verified executable install/doctor/run/stop/recovery/debug commands | H-14, S-13, W-12 |
| [ ] | R-04 | Release excludes raw UID images, credentials, logs, environments and weights; resources have complete provenance/licensing | R-02, S-14 |
| [ ] | R-05 | Rebuild frozen environment from clean checkout and rerun offline checks without legacy/local-path dependency | R-01, R-02, T-14 |
| [ ] | R-06 | Delivery claims match actual meal/round/upgrade acceptance; screenshots or pytest counts cannot replace completion | R-03, R-05, W-12 |
| [ ] | R-07 | Reproduce explicit scope on another Windows machine; deployment compatibility remains limited until then | R-05, R-06 |
| [ ] | R-08 | Extract components only for demonstrated reuse after accepted activity, retaining focused samples; no premature generic engine | R-06, K-14 |
| [ ] | R-09 | Give later stages/recipes/accounts separate goals, resource differences and acceptance lists; no blanket rollout | R-06, R-08 |
| [ ] | R-10 | Complete version records, ledger and recovery package; normal push and remote SHA verification only with explicit user authorization | R-04, R-06 |
| [ ] | R-11 | Formal runtime source/package and clean-Windows reproduction: resources/models/config/no-host dependency; development-copy tests insufficient | R-02, R-05, R-06 |
| [x] | R-12 | Pilot Linux standalone frozen rebuild/full tests plus sdist/wheel installation/native resource loading via check_standalone.py; not R-11 Windows acceptance | K-15, T-16 |
