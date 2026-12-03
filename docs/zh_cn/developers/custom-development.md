# Custom components

Use Custom for domain computations, specialized recognition or necessary special interactions that Pipeline cannot express simply. Keep ordinary clicks, keys and UI transitions in Pipeline. MaaEnd restaurant decisions and continuous combat loops are different patterns, not universal templates.

Start with in-process Python registration. AgentServer, Go/C++ and GUI are not prerequisites. State the missing capability and input/output contract first.

## Recognition and decisions

Recognition consumes the supplied current image and explicit parameters, returning boxes, facts, confidence or unknown reasons. It never clicks, presses keys or changes scenes. Analyze multiple ROIs in the same frame. Invalid parameters/images, absent targets and algorithm errors are distinct, never a fabricated successful empty box.

Test positives, similar negatives, occlusion, absence and box location. Verify return formats against the pinned Python binding, not Go wrappers.

A pure decision takes observations, confirmed state and goal, returning one intent, wait or unknown. It touches no SDK/files/sleeps. Supply clock readings as data for replayable tests. Update state only from confirmed facts and distinguish pending/submitted/framework-complete/game-confirmed. A cache is not inventory truth; order disappearance may be departure/occlusion.

## Actions and lifecycle

Use the current Context for required nested operations. Never wait for a new task queued on the same Tasker. Borrowed handles cannot outlive the callback or be handed to surviving threads; persist data only.

Use named parameters, check Jobs, bound waits and release held input in finally. Exceptions preserve reasons on explicit failure paths. After stop, send no last rescue action. SDK stop alone means neither user cancellation nor business success.

If measurements justify a persistent Custom loop, restrict it to one real-time phase: fresh observation, cancellation/deadline check, bounded action, change verification and recognized settlement/unknown exit. Record phase costs and worst stop response; never wrap the whole activity in an opaque loop.

Parameters require versions, types and ranges; no arbitrary scripts, process names or system commands as business parameters. Workspace integration uses an optional protocol, not parent imports. Pass relevant native/domain/image/stop tests before connecting the component to the activity.
