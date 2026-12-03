# Getting started and command inventory

Read root README/AGENTS, [requirements](../../requirements.md), [MAA contracts](../../maa-contracts.md), [pilot scope](../../pilot.md) and [historical TODOs](../../../todo/README.md). A pilot and experimental round executor exist; full-round and upgrade acceptance do not. Do not restore the archived environment or resume cancelled gameplay from old checklists.

Use uv/Python 3.11–3.13 and `uv sync --frozen`. Standard-library documentation checks need no SDK, parent repository, .git or Workspace. Models/configuration use explicit paths.

## Commands

Run from this repository root. This table describes actual capability, not placeholder future entrypoints.

| ID | Status | Command / capability | Evidence and limits |
|---|---|---|---|
| CMD-01 | Runnable, no desktop | `uv run --no-project python tools/check_development.py` | [Static checker](../../../tools/check_development.py): docs, task dependencies, common source coupling |
| CMD-02 | Runnable, no desktop | `uv run --no-project python -m unittest discover -s tests -p 'test_development_docs.py' -v` | [Negative/relocation tests](../../../tests/test_development_docs.py) |
| CMD-03 | Runnable, no desktop | After frozen sync: `uv run --frozen pytest -q tests/test_native_contracts.py` | First run `uv run --frozen maa-starrail models --bundle .local/models`; verifies actual library/binding 5.16.1 |
| CMD-04 | Runnable, no desktop | `uv run --frozen pytest -q`; `uv run --frozen ruff check src tests --exclude tests/test_development_docs.py` | Native resources, 31 real images, pure pilot/lifecycle/wrong-UID cases; not device acceptance |
| CMD-05 | Implemented; Windows unaccepted | `uv run --frozen maa-starrail doctor --config .local/pilot.json`; `uv run --frozen maa-starrail run-single-delivery --config .local/pilot.json --max-actions 1`; `uv run --frozen maa-starrail stop` | Configure per README; first single action, then remove bound for a meal. F8/Ctrl+C cancel; uncertain release quarantines. No resume command. Insufficient integrity returns `Blocked: elevation_required`; `--elevate` restarts the same subcommand once via UAC |
| CMD-06 | Runnable, no desktop | `uv run --frozen maa-starrail analyze tests/fixtures/audit26.webp --models .local/models` | Memory controller; observations/proposals only, no input |
| CMD-07 | Runnable, no desktop | `uv run --no-project python tools/check_standalone.py --models .local/models` | Temporary standalone frozen rebuild/tests, wheel installation/resource loading; cleanup guaranteed; not Windows acceptance |
| CMD-08 | Experimental; round unaccepted | `uv run --frozen maa-starrail run-round-1-1 --config .local/pilot.json` | Exposed in CLI; historical experiments in pilot.md do not establish a complete passing round. Gameplay remains cancelled |

CMD-01 does not execute this table, check network sources or prove game safety. It does not validate heading anchors, arbitrary dynamic imports or every external dependency; see [boundaries](standalone-repository.md).

## Starting authorized work

Select a TODO ID, dependencies and deliverable. Record facts, unknowns and goal in the [experiment template](templates/experiment.md), choosing validation before editing. Do not restore old packages or inject parent modules just to run a historical command.

The runtime project already exists. Change dependencies with uv add/remove and keep the lock synchronized. Use frozen environments for game/SDK tests and standard-library tools where applicable; project versions, not global packages, govern execution.

Core owns lease/configuration/stop/evidence without Workspace, agy or gdesk. Selected Workspace coordination must validate mutual exclusion and lost-contact behavior; optional does not mean bypassable on failure. [Windows acceptance](field-validation.md) remains separate from cloud checks.
