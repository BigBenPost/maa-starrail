# Developer handbook

This handbook defines how to develop, debug, verify and deliver maa-starrail. Architecture defines system behavior; this guide defines how a change obtains credible evidence. The single-delivery pilot and experimental round command have offline regressions, but Windows input and real business completion remain unaccepted. See [pilot evidence](../../pilot.md). Gameplay work remains cancelled; documentation maintenance does not resume it.

The guide draws on MaaEnd `69f983b`: small changes, recognition before input, positive/negative images and layered checks. It does not copy Go/C++ builds, 720p coordinates or assume a full CI team. This repository is self-contained. The historical `docs/zh_cn/developers` path is retained for compatibility.

| Task | Read |
|---|---|
| First visit / runnable scope | [Getting started](getting-started.md) |
| Feature or fix | [Change workflow](development-workflow.md) |
| Ownership / reviewability | [Coding standards](coding-standards.md), [architecture](../../architecture.md) |
| Recognition/action/transition nodes | [Pipeline development](pipeline-development.md) |
| Complex decisions / special actions | [Custom development](custom-development.md) |
| Tests and images | [Testing](testing.md) |
| Failure, stall or latency | [Debugging](debugging.md) |
| Real Windows validation | [Field validation](field-validation.md) |
| Review, commit and delivery claims | [Review/delivery](review-delivery.md) |
| Standalone boundaries / optional integration | [Standalone repository](standalone-repository.md) |

Reusable records: [experiment](templates/experiment.md), [node card](templates/node-card.md), [bug report](templates/bug-report.md). Raw evidence stays in ignored artifacts; reviewed sanitized conclusions may enter project docs.

```mermaid
flowchart LR
    A[TODO and observable goal] --> B[Facts unknowns one hypothesis]
    B --> C[Offline reproduction and minimal change]
    C --> D[Affected regressions]
    D --> E[Bounded device experiment when needed]
    E --> F[Expected actual evidence]
    F --> G[Status and reproducible delivery]
    E -->|Failure without new evidence| H[Stop repetition; locate first unconfirmed transition]
    H --> B
```

Developers/agents execute this workflow autonomously within authorization; it adds no per-step approval. Mark missing screenshots/privileges/device results blocked and continue independent work. Static tooling cannot prove experiments occurred. Runtime, image and field evidence remain distinct; Framework Succeeded, logs and test counts cannot replace business outcomes.
