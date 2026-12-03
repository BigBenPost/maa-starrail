# Pipeline nodes

Start with a [node card](templates/node-card.md): responsibility, prior screen, recognition, ROI/template source, action, expected next state, error exit and evidence. Unsampled coordinates/prompts remain uncalibrated, not usable resources.

Decide whether a node detects or acts. A caller seeking detection invokes pure recognition; it must not also click settlement or advance dialogue.

## Flow

1. Entry recognition is a real prerequisite; DirectHit cannot prove a scene.
2. `next` uses ordered first-match selection. Put necessary terminal/modal states first and explain why fallbacks do not hide others.
3. Confirm the next state before another action. Tutorial prompts, mode changes, production readiness, slot arrival, delivery and settlement are separate observations.
4. Put next-timeout on_error on the parent; action failure exits on the action node. Recovery retains the original fault and incomplete-goal reason.
5. Leaves end chains, not goals. Goal, unknown and recovery exits use distinct reasons.
6. JumpBack handles recognized repairs and verifies return. Unconditional ESC, random clicks or restarts cannot conceal unknowns.

## Parameters and calibration

Use the raw 1920×1080 client contract consistently for images, boxes, target, Custom and capture. Do not copy MaaEnd’s 720p values. Prefer recognition boxes for targets; fixed points still need confirmed-state guards.

Changes to templates, ROI, thresholds or expected text require affected positives and similar negatives. Assert box location when similar buttons coexist. Text must match the actual prompt; full-screen generic Chinese confirmation/completion words are not universal recognition.

Use MAA-supported JSONC, NodeAttr and composite recognition. Validate through the actual bundle/schema/checker and resource regressions, not a flat-JSON parser claiming full support. Reload changed resources; restart and verify versions for changed callbacks/runtime so an old process is not tested accidentally.

Retain source/resource versions, positive/negative samples, expected matches/boxes, actual results, full next/error paths and necessary device transitions. Dedicated resource-tool TODOs remain open where unimplemented. CMD-01 proves document structure only.
