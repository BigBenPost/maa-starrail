# Debugging and experiment budgets

Find the first unconfirmed transition instead of changing macros until one happens to finish. Use the [bug](templates/bug-report.md) and [experiment](templates/experiment.md) templates.

## Before an experiment

Record start state, goal, one hypothesis, observable expected change, allowed actions, maximum time/attempts and stop conditions. Fix code/dependency/resource/model versions and configuration differences. Preserve existing raw failure evidence; never overwrite all PNGs in a shared directory.

Default to at most three attempts per hypothesis. Two consecutive failures at the same point without new evidence stop repetition and trigger offline diagnosis. This does not stop independent authorized work. A different budget may be justified before starting, never silently reset after failure.

| Layer | Question | Evidence |
|---|---|---|
| Environment | Correct window, privilege, desktop, dimensions and fresh frame? | Target identity, actual frame/capture time; process existence alone is insufficient |
| Recognition | Correct precondition and location? | ROI, candidates, thresholds, box, similar negatives |
| Decision | Same frame and confirmed state? | Observation, unknown fields, intent and rationale |
| Input | Correct parameters, completed job, accepted action? | Timestamps, SDK result, actual before/after change |
| Transition | When did the next state appear; modal/animation remaining? | Local frame sequence/video and action timeline |
| Result | Goal, recovery leaf or stop-produced framework success? | Goal evidence, cancellation reason, terminal node and release |

One final image cannot establish animation timing. Sparse screenshots cannot support subsecond precision. Add local sampling and monotonic action timestamps when needed; sample interval is not exact animation duration.

## After failure

1. Identify the last confirmed state and first unconfirmed transition.
2. Explain observations and remaining alternatives before changing code.
3. Choose the smallest experiment distinguishing two explanations, such as whether input takes effect after a prompt becomes ready.
4. Change one main factor, run offline regression, then necessary device checks.
5. Reject/revise unsupported hypotheses and link each new conclusion to evidence; do not claim every issue solved.

Repeated clicks, added sleeps/timeouts, full-screen OCR, killing unknown processes or replacing the whole driver can hide multiple faults. A capture/controller/coordinate change is its own experiment and requires dependent resource validation.

## Performance

Measure capture, recognition, decisions, queueing, input, game waits and writes separately. Look for repeated capture, oversized OCR, hot-loop images, waiting on old jobs, model round trips and process restarts. Measure the real path rather than deriving throughput from rate_limit.

Timed operation cannot depend on model replies per action. End an unprepared attempt and improve local strategy. Automation stop is not game pause; recovery rechecks the start state.
