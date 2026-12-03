# H: Minimal host and SDK adapter

> **Cancelled on 2026-11-22 at the user’s request.** All unfinished/optional tasks remain cancelled. Original IDs, checks, dependencies and historical evidence are preserved; unchecked rows are not an active queue. Resumption needs an explicit new request. English editorial update: 2026-12-03; no acceptance status changed.

| Status | ID | Work and completion evidence | Dependencies |
|---|---|---|---|
| [x] | H-01 | Independent uv package/CLI with src layout established; no legacy imports or parent-path runtime dependency | D-01, D-03, D-09 |
| [x] | H-02 | maafw pinned to 5.16.1; startup checks binding/library versions; native contracts run frozen | H-01, D-02 |
| [x] | H-03 | Strict JSON config/CLI rejects duplicate, unknown, missing keys and Booleans substituted for numbers; paths resolve from config | H-01, D-09 |
| [x] | H-04 | Thin native/Context action mapping implemented; domain remains pure data; default memory controller rejects input | H-02, D-09 |
| [ ] | H-05 | Implement owned ControlLease and explicit optional Workspace adapter; unavailable selected mode blocks without parent imports | H-03, S-02 |
| [ ] | H-06 | Implement read-only discovery/binding with explicit exe, PID, creation time, HWND, client area, focus, interactive desktop and privilege conclusions | H-04, H-05, D-05 |
| [ ] | H-07 | Explicit resource/model loading, job checks and provenance hashes; missing/corrupt inputs never produce ready state | H-02, P-01, P-02 |
| [x] | H-08 | Custom registration results/lifetimes retained; actual registration, wrong-UID, no-input recovery and tutorial memory transitions pass | H-04, D-09 |
| [ ] | H-09 | Bind one Tasker to resources/controller; check connection/inited; handle repeated connect/close and partial failures | H-06, H-07, H-08 |
| [ ] | H-10 | Bound connection/resource/recognition/action/stop waits with common cancellation/total-deadline checks | H-09, S-01 |
| [ ] | H-11 | Doctor reports resources, window, capture quality, dimensions and UID separately; read-only success does not prove input | H-10, O-02, O-03 |
| [ ] | H-12 | Create task-goal/session entry; start explicit Pipeline only after preflight; commit result atomically once | H-11, S-09, P-03 |
| [ ] | H-13 | Associate tasks/nodes/recognition/actions/timing through Tasker/Context sinks; never dump credential-bearing configuration | H-09, S-10 |
| [ ] | H-14 | Verify arbitrary cwd, config failure and cancellation during resource loading; document minimal host and boundary tests | H-12, H-13, T-04 |
| [x] | H-15 | Integrity checks, `Blocked: elevation_required` and one-time elevated restart implemented; child exclusively owns lease and journals both levels; offline decision/command tests pass, real input remains W-03 | H-03, H-04, D-05 |
