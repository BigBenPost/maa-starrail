# Architecture and dependency boundaries

One process hosts one task; one controller sends input. MAA Pipeline drives UI states. Pure domain decisions remain separate from SDK, files and OS input. Reuse MAA resources, composite recognition, Context and events instead of rebuilding its node engine in the host.

```mermaid
flowchart TD
    CLI[Configuration target budget] --> Host[Host: lease session lifecycle]
    Host --> Backend[MAA: Controller Resource Tasker]
    Backend --> Pipe[Pipeline: navigation tutorial settlement upgrade]
    Pipe --> Observe[Same-frame recognition]
    Observe --> Decide[Pure Python domain]
    Decide --> Intent[One intent and expected change]
    Intent --> Pipe
    Backend --> Journal[Events and business evidence]
    Journal --> Host
    Host -->|After confirmed stop and release| Agent[Optional external takeover]
    Agent -->|Reobserve within original budget| Host
```

## Ownership

| Component | Owns | Must not do |
|---|---|---|
| Host | Configuration, budget, run IDs, target binding, lease, cancellation, result commit, handoff | Guess tutorials/orders, alternate production by loop parity, invoke a CLI per click |
| MAA adapter | Initialization/binding, resources/models, jobs/events, stop completion | Add a second business state machine, silently switch controller/coordinates, load legacy code |
| Pipeline | Recognized UI transitions, action conditions, loading and explicit popups | Replace state with fixed waits, interpret no recognition as completion, loop blindly |
| Observation | Current-frame ROI/templates/colors/necessary OCR; sourced facts and unknowns | Click/restock, reuse another run’s last screenshot, interpret unknown as empty |
| Domain | One intent from observed/confirmed state; pure state updates | Depend on SDK/Win32, sleep, capture, write files or send input |
| CustomAction | Adapt decisions to Context; short actions or a bounded real-time phase | Bypass stop/lease; queue a task on the same Tasker and wait inside its callback |
| Journal | Associate run/task/node/reco/action, business changes and exit reasons | Substitute log counts, last PNG or Framework Succeeded for goals |

Domain does not depend on adapters; adapters do not import business strategy. The host composes them. Borrowed Context objects stay within their valid callback lifetime, never in threads surviving callback return.

## Current implementation and possible later layout

H-01 created the independent uv project. Current modules under `src/maa_starrail` include config, domain, lifecycle, models, native, windows, pilot, runtime and cli; packaged resources live in `assets/resource`, tests in `tests`. Do not create empty app/maafw packages without a need. The following is a future responsibility layout, not an inventory of implemented directories:

```text
src/maa_starrail/
  app/          # configuration, sessions, results, cancellation, lease adapters
  maafw/        # SDK versions, Controller/Resource/Tasker, events
  domain/       # observations, intents, kitchen state and strategy
  custom/       # thin callback adapters
  integrations/ # explicit optional protocols; never imported by domain
assets/
  interface.json
  tasks/
  resource/pipeline/
  resource/image/
tests/
  contracts/
  domain/
  recognition/
  windows/
artifacts/      # ignored run evidence, raw samples and logs
```

Use in-process Python Custom initially, without AgentServer. Project Interface declares this project’s resources/tasks, not a GUI build. Native bindings can register Custom directly; a later general client needs its own controller/coordinate verification.

## Optional integration

Installation, checks, tests and supported execution must work outside Workspace. ControlLease, configuration, user data, results and stop are core; Workspace/agy/gdesk adapters are optional. Core cannot implicitly depend on parent paths, private scripts or a local MaaEnd installation. Inject integrations through configuration/interfaces, never sys.path or parent-script execution.

Explicit Workspace mode needs the existing shared control protocol in addition to the core lease; a differently named independent lock does not prevent competing input. `S-02`/`H-05` verify protocol, lock order and lost-contact behavior. Unavailable adapters block input.

Unknown states first stop and confirm release, then emit a generic checkpoint. External takeover may resume from new observations within the original budget; without a takeover agent, return NeedsAgent normally. agy, gdesk, M7A and daily orchestration are not startup dependencies and are never automatically scheduled.
