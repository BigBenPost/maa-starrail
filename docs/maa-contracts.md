# MaaFramework contracts

Baseline: MaaFramework v5.16.1 / `ea944bd` and MaaEnd `69f983b`; see [sources](upstream-decisions.md). These are required implementation contracts. Actual implemented/verified scope is recorded in [pilot evidence](pilot.md), not implied by this specification.

## Initialization and resources

1. Lock Python/maafw through uv and report actual binding/library versions. Re-run contracts after version changes; never follow latest implicitly.
2. Resolve configuration/user-data paths explicitly, independent of cwd or an adjacent MaaEnd installation. Models require source, version/digest and integrity checks.
3. Load Resource bundles and await results. Validate defaults, nodes, images and models. Register required Custom callbacks and check registration/lifetime.
4. Bind one Win32 Controller to the verified game window with explicit capture/input methods. Verify image and input coordinates against the raw 1920×1080 client area.
5. Await connection and check Tasker.bind/inited. Resource loading, window discovery and game input acceptance are separate gates.

No platform overlay is required initially. Future overlays must define base/controller/task precedence; a `next` array override replaces rather than appends. Never copy MaaEnd’s 720p coordinates directly.

## Pipeline

- The entry node is recognized too. DirectHit is for trusted routing, computation or explicit termination, never proof of a scene.
- `next` order is priority: the first match executes. An always-matching branch can hide other states.
- Recognize, perform one clear action, then recognize again. Short local combinations require evidence that no intermediate state needs a new decision.
- `timeout` primarily bounds next-recognition waiting, not a whole task or long Custom callback. Host and Custom have independent deadlines.
- A next-recognition timeout uses the parent’s on_error; action failure uses that action node’s on_error. Preserve the original failure reason.
- A leaf ends the chain, not necessarily the goal. Recovery, unknown and success need different business reasons.
- JumpBack is for explicit recognized interruptions, with a verifiable return state; never unlimited retries.
- Prefer recognizing the next state for animation synchronization. If stability is required, choose suitable freezes ROI/deadlines. Preserve evidenced press/production durations; do not zero all waits.

## Same-frame recognition and decisions

An observation batch shares frame_id, capture time, dimensions and target identity. Composite recognition or `run_recognition` / `post_recognition` uses that frame instead of recapturing per candidate. Recheck validity before the next action; shared frames do not authorize replay across actions.

Distinguish a match, confirmed non-match, recognition failure and unknown critical facts. Missing results do not mean zero inventory, closed menus, collected rewards or vanished orders. Use OCR for meaningful text; templates/colors also require calibrated positive and negative examples.

Pure Python decisions return intents. Prefer enabling/configuring predefined nodes when scheduling is needed. A persistent Custom loop may cover only one bounded real-time phase with observable exits, stop response and measured costs; never hide the entire activity in an opaque loop.

## Context and callbacks

- `Context.override_pipeline` affects the current task; Resource overrides affect shared resources and later tasks.
- A new post_task does not inherit previous dynamic Context state. Initialize stages/recovery explicitly and reconstruct facts from the current screen.
- Nested recognition/tasks inside callbacks use the current Context. Never queue on the same Tasker and wait for that queued task from its callback.
- Borrowed Context/handles remain within callback lifetime. Persist only data, never SDK objects, pointers or image views.
- Use named input parameters, bounded job waits and guaranteed release. Check callback registration and underlying Job results.

## Host privileges

UIPI filters window messages and `SendInput` by process integrity. Lower-integrity input to a higher-integrity window can be discarded despite SDK success. `StarRail.exe` requests `requireAdministrator` and runs at High integrity; the host needs the same or higher level. Submitted does not mean accepted.

Compare host/target integrity before running. An unreadable target level is unknown and requires elevation, not an assumption. Elevation restarts the same subcommand once with a retry marker; the child owns the lease, journal and target evidence, while the launching parent sends no input. Rejection/restart are explicit outcomes with reasons. Upstream MaaEnd expresses this through ProjectInterface `permission_required`, with client-controlled restart.

## Stop and completion

Verified v5.16.1 behavior allows post_stop to return Succeeded for an interrupted Pipeline. Framework success cannot override host cancellation or business failure.

Latch cancellation before requesting stop. Confirm work completion and this run’s input release within a deadline. Otherwise retain quarantine and do not hand off. A callback requesting stop must not block waiting on the same Tasker’s stop job.

The [session protocol](session-evidence.md) determines results. Test startup, stop, recovery, exceptions and timeouts against real contracts, not only always-successful mock Jobs.
