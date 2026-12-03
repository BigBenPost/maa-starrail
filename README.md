# maa-starrail

> **Gameplay backlog cancelled on 2026-11-22 at the user’s request.** Historical unfinished tasks are retained for traceability and do not authorize execution. Current maintenance aligns documentation and tooling only.

This standalone Windows activity executor includes a preparation tutorial/single-delivery pilot for 绒绒号 1-1 and an experimental `run-round-1-1` command. Native SDK, image and pure-decision offline tests provide bounded implementation evidence. **Windows input, actual delivery, full-round completion and upgrades have not been accepted.** The earlier “continuous production not implemented” statement was stale: a round implementation exists, but its presence is not acceptance. [Pilot evidence](docs/pilot.md) separates the historical experiments and limits.

Daily M7A remains independent. The first acceptance goal is one correct meal delivered to the matching customer with an observed revenue increase on test account 4; full-round settlement and upgrades require separate evidence. The pilot starts at the 1-1 preparation page, an annotated tutorial state, or a running kitchen with a recognizable item. It uses current-frame item/order boxes and confirms parfait departure, order changes and revenue. Missing ingredients or unknown states must not trigger blind drags or automatic restarts.

Source, assets, tests, tooling and required docs belong here. No core dependency on Workspace, agy, gdesk or the archived prototype is allowed. Optional Workspace coordination must fail closed when selected but unavailable.

Read the [developer handbook](docs/zh_cn/developers/README.md) before implementation, debugging or device work. Design documents define behavior; the handbook defines how to change and verify it.

## Reading order

1. [Requirements](docs/requirements.md): goals, exclusions and acceptance gates.
2. [Architecture](docs/architecture.md): host, MAA, Pipeline, Custom and domain ownership.
3. [MAA contracts](docs/maa-contracts.md): versions, recognition, actions, overrides and stop semantics.
4. [Sessions and evidence](docs/session-evidence.md): results, budgets, cancellation and ownership.
5. [Activity state machine](docs/activity-state-machine.md): tutorial, operation, settlement and upgrade conditions.
6. [Verification](docs/verification.md): contracts, images, simulation and Windows evidence.
7. [Upstream decisions](docs/upstream-decisions.md): pinned sources and unresolved decisions.
8. [Historical TODO index](todo/README.md): stable IDs and evidence; cancelled tasks remain cancelled.

## Installation and offline checks

Use uv and Python 3.11–3.13 from this repository root. Models download only through the explicit command; sources and SHA-256 values are pinned and weights stay out of Git.

```bash
uv sync --frozen
uv run --frozen maa-starrail models --bundle .local/models
uv run --frozen pytest -q
uv run --frozen ruff check src tests --exclude tests/test_development_docs.py
uv run --no-project python tools/check_standalone.py --models .local/models
uv run --frozen maa-starrail analyze tests/fixtures/audit26.webp --models .local/models
```

`analyze` uses a memory controller and emits observations/proposed actions without desktop input. The historical image regression set has 31 UID-masked samples, none proving successful completion. Missing required models/samples fail the corresponding tests.

Documentation tools require neither SDK, Workspace nor Git:

```bash
uv run --no-project python tools/check_development.py
uv run --no-project python -m unittest discover -s tests -p 'test_development_docs.py' -v
```

These check dependencies, common coupling and standalone documentation structure. See the [command inventory](docs/zh_cn/developers/getting-started.md) for exact scope.

## Windows entrypoints, when gameplay is explicitly resumed

Follow [field validation](docs/zh_cn/developers/field-validation.md): read-only checks, then one bounded reversible input. Use test account 4 and stop M7A, gdesk and other input owners. The standalone lease cannot exclude programs that ignore its protocol.

Copy [pilot configuration](config/pilot.example.json) to `.local/pilot.json` and supply actual UID, decimal HWND and executable path. Placeholders are rejected; relative paths resolve against the configuration directory. Workspace mode is unimplemented and blocks when selected.

```powershell
uv run --frozen maa-starrail doctor --config .local/pilot.json
uv run --frozen maa-starrail run-single-delivery --config .local/pilot.json --max-actions 1
uv run --frozen maa-starrail run-single-delivery --config .local/pilot.json
```

The CLI also exposes `run-round-1-1`; consult pilot evidence before considering it. It is experimental and does not bypass the single-action/delivery gates.

`StarRail.exe` requests administrator privileges and runs at High integrity. UIPI can discard Medium-host input while the SDK reports success. Doctor/run compare host and target integrity before acquiring control; insufficient privileges produce `Blocked: elevation_required` with both levels. `--elevate` restarts the same subcommand once through UAC; the child owns lease/evidence, and UAC rejection/cancellation is explicit.

Doctor is read-only: a pass establishes window/client-area/model/UID checks, not working input. `--max-actions 1` intentionally ends as NeedsAgent; inspect preflight.png, post_stop.png and release evidence. Only after that experiment passes should a complete delivery be attempted. The pilot requires foreground focus, a raw 1920×1080 client area, and stable HWND/PID/process creation time/executable/interactive desktop. It does not activate windows, log in, switch accounts, start or close the game.

Cancel with F8, Ctrl+C or `uv run --frozen maa-starrail stop` in another terminal. Stop only acknowledges the request; confirm stopping/release in that run’s result.json. The lease is fixed at `%LOCALAPPDATA%/maa-starrail/control/`, independent of cwd/config. A crash or uncertain release preserves the lock/quarantine. Do not delete an old lock and retry until the old process, jobs and inputs are confirmed stopped. No recovery command currently exists.

Each run writes separate `artifacts/runs/<task_id>/<run_id>/` evidence without deleting previous images. Non-success exits with code 2. After a single delivery the executor stops, **but the game timer continues**; this command is not a whole-round executor.

## Delivery boundary

Historical TODO checks certify only their stated artifacts and tests. Cross-process budget recovery, Workspace coordination, multidigit revenue positives and further exceptional images remain unresolved, and the backlog is cancelled. Use resource-driven Pipeline transitions and focused Python Custom decisions if gameplay is resumed. Measure real phase costs before introducing a persistent Custom loop, Go/C++ services or a general game engine.
