# Standalone repository and optional integrations

maa-starrail is now a standalone repository. The earlier plan to split it from Workspace is historical. This boundary does not establish a clean Windows installation or gameplay acceptance.

## Project ownership

Own source, resources, model metadata, configuration validation, run/stop, leases/quarantine, tests, tools, docs, licensing and version records. pyproject.toml, uv.lock and packaged assets exist. Standard-library tools need no parent repository or Git metadata. Independent Windows installation, licensing and release checks remain in the cancelled R backlog.

Defaults contain portable examples, never personal UIDs, paths or private services. Resolve model/config/data paths from package resources or explicit configuration. Installation may be read-only; write runtime material to artifacts or user-data roots, not parent repositories.

| Capability | Core contract | Optional integration |
|---|---|---|
| Input ownership | ControlLease, confirmed release, quarantine | Workspace additionally satisfies existing M7A/gdesk exclusion |
| Unknown state | Generic checkpoint and NeedsAgent | Agent/human reads it and takes over |
| Capture/input | One bound MAA Controller | External takeover starts a separate session, never concurrent input |
| Task start | Owned goals, parameters, budget/results | Other tools call public entrypoints |
| Evidence | Owned format/version/data root | Consumers read public results without private directory assumptions |

Core imports no specific integration and installation needs no agy/gdesk/Workspace. Selected Workspace mode must pass exclusion/lost-contact checks and blocks if unavailable. Both modes need real input/cancellation acceptance; dependency injection alone proves neither.

No sys.path injection, parent imports, adjacent MaaEnd discovery, private script paths or implicit external commands. `S-02`/`H-05` define testable protocols/lock order, not a hastily chosen new lock name or plugin system.

## Checks and limits

CMD-01 validates in-project relative document links, rejects common private imports/sys.path mutations and checks the TODO graph. CMD-02 copies the project without Workspace/.git and runs tools from another cwd. These do not cover all dynamic dependencies, URL availability or heading anchors, nor replace wheel/source/clean-Windows tests. `T-12`/`R-05`/`R-11` retain runtime acceptance scope.

CMD-07 makes a temporary standalone copy, runs frozen full tests, builds sdist/wheel, then installs and loads native resources from another cwd. It explicitly copies three verified OCR files, needs no adjacent game tools and cleans up on success/failure. Its Linux result covers the pilot package boundary, not `R-11` clean-Windows reproduction.

The historical extraction checklist required clean dependency/resource/offline/Windows reproduction; packaged assets/config/licenses/links free of private Workspace material; independent CI/version/release; public-protocol-only external callers; and an explicit history migration plan. Repository separation is now complete, but these acceptance items are not inferred from it. This documentation task neither creates another remote nor rewrites history.
