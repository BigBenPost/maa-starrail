# Initial activity state-machine draft

This specifies execution structure, not unverified game rules, coordinates or timing. Populate tutorial sequences, orders, recipes and pass criteria from real samples.

```mermaid
stateDiagram-v2
    [*] --> Preflight
    Preflight --> Blocked: Environment or target invalid
    Preflight --> Locate: Target verified
    Locate --> Tutorial: Recognized tutorial
    Locate --> Ready: Recognized preparation page
    Tutorial --> Tutorial: One recognized action and postcondition
    Tutorial --> Ready: Tutorial completion confirmed
    Ready --> Business: Recipe and minimal actions verified; start
    Business --> Settlement: Actual settlement recognized
    Settlement --> GoalVerified: Passing-round goal evidence
    Settlement --> Upgrade: Upgrade goal and pass confirmed
    Upgrade --> GoalVerified: Upgrade effect confirmed
    Business --> GoalVerified: Single delivery and revenue confirmed
    Locate --> Stopping: Unknown or failure
    Tutorial --> Stopping: Unknown or failure
    Business --> Stopping: Unknown or failure
    Settlement --> Stopping: Unknown or failure
    Upgrade --> Stopping: Unknown or failure
    GoalVerified --> Stopping: Preserve goal evidence
    Stopping --> Released: Work and input release confirmed
    Stopping --> Quarantined: Release uncertain
    Released --> [*]: Commit result by reason
    Blocked --> [*]
    Quarantined --> [*]
```

Cancellation, focus loss, identity change or deadline can send every running state to Stopping; the diagram shows only primary business edges. GoalVerified is candidate evidence: final Succeeded still respects cancellation/deadline/release priority.

## Phase contracts

| Phase | Preconditions | Allowed action | Postcondition | Unknown handling |
|---|---|---|---|---|
| Locate | Bound account and identified scene | Known entry/navigation | Target tutorial/preparation page | Stop/handoff; do not explore arbitrary menus |
| Tutorial | Specific prompt and interactive target | One permitted action or verified short sequence | Next prompt, resource change or tutorial end | Save prompt and failing step |
| Ready | Preparation page/tutorial state matches goal | Start only when all prerequisites pass | Operating page and actual timer | Do not start while waiting for cloud strategy |
| Business | Orders, ingredients, devices and slots sufficiently known | One delivery/production/restocking intent | Corresponding game change | End attempt with unknown reason |
| Settlement | Actual settlement screen | Read result; continue only for goal | Pass values/next page | Returning from page is not passing |
| Upgrade | Known entry and required goal | Selected upgrade | Level/resource/effect change | No blind clicks that may spend resources |

## Kitchen domain

Model orders, dishes/recipes, inventory, stations, intermediate products, output slots, customers and revenue separately. Empty, busy, ready and unknown are not one Boolean. Customer positions are observations, not permanent identities; disappearance can mean timeout/occlusion rather than delivery.

The initial single-meal strategy selects verifiable actions: deliver a matching finished item; execute the next production segment when ingredients/station are ready; restock only confirmed shortages; wait for readiness during production. Calibrate recipes/priorities from actual rules; this draft is not an accepted gameplay algorithm.

Each intent has preconditions, expected change and deadline. Never update inventory/slots solely by action counts. Read actual revenue and corroborate it with order/delivery changes. Network, animation and production completion depend on observable states; a justified fixed delay can be an input parameter, not a success criterion.

## Expansion

Prove a single meal at G3 before adding customer scheduling/full operation. Without measured need, do not add optimal queue solving, patience prediction, recipe DSLs, navigation frameworks or multi-account loops. Later stages/upgrades each need new states, resource versions and acceptance samples. Experimental round code does not waive these gates; the backlog remains cancelled.
