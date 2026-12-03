# O: Real images and same-frame observation

> **Cancelled on 2026-11-22 at the user’s request.** All unfinished/optional tasks remain cancelled. Original IDs, checks, dependencies and historical evidence are preserved; unchecked rows are not an active queue. Resumption needs an explicit new request. English editorial update: 2026-12-03; no acceptance status changed.

| Status | ID | Work and completion evidence | Dependencies |
|---|---|---|---|
| [x] | O-01 | 31 UID-masked real regression images and manifest are self-contained; original user archive untouched and account images excluded from runtime package | D-07 |
| [ ] | O-02 | Validate capture quality/dimensions; distinguish black/wrong/frozen frames from legitimate static pages; never switch capture silently | O-01, H-04, D-05 |
| [ ] | O-03 | Calibrate test UID ROI/recognition/exact match with occlusion, similar-digit and no-UID rejection samples | O-01, D-05 |
| [ ] | O-04 | Calibrate scenes/entries/preparation with positives, confusing negatives and expected boxes | O-01 |
| [ ] | O-05 | Calibrate loading/actual modals and closability/completion; recognition failure does not mean disappearance | O-01, O-04 |
| [ ] | O-06 | Annotate tutorial prompts/targets before and after, including input-allowed/forbidden states per step | O-01, D-07 |
| [ ] | O-07 | Calibrate actual operation, remaining time and progress; prove tutorial images are not confused with operation | O-01, D-10 |
| [ ] | O-08 | Calibrate orders/customers/slots; distinguish empty, occluded, departed and completed; IDs cannot permanently encode coordinates | O-07 |
| [ ] | O-09 | Calibrate inventory, stations and ready signals; distinguish shortage, production and full slots visibly | O-07, D-10 |
| [ ] | O-10 | Calibrate revenue changes, final score and pass; abnormal OCR cannot be extrapolated from a prior value | O-07, D-10 |
| [ ] | O-11 | Calibrate upgrade page/cost/level/effect; entry recognition alone is not upgrade success | O-01, D-10 |
| [ ] | O-12 | Typed Observation with same-frame source/time/target/confidence/unknown reason; share images for required ROIs | O-02, O-08, O-09, D-09 |
| [ ] | O-13 | Candidate icon/text sets and explicit rejection policy with justified thresholds; do not transplant MaaEnd icon engine wholesale | O-12, T-08 |
| [ ] | O-14 | Measure capture/recognition, cursor occlusion and stale frames to justify intent validity and loop budgets from device evidence | O-12, O-13, W-02 |
| [x] | O-15 | Pilot real preparation/tutorial/instructions/small-large order/failure regressions with ROI, thresholds, sanitization and limited coverage; not all O tasks | O-01, D-09 |
