# 绒绒号 1-1 pilot and historical round notes

## Current evidence boundary

Editorial reconciliation: 2026-12-03, against repository baseline `e18203f8ce9f37b6071d1f2c756d316bc3c8754a`. Gameplay remains cancelled under the 2026-11-22 user decision. This document preserves earlier observations and later operational claims while distinguishing them from accepted results. No gameplay or new device experiment was performed for this documentation update.

The repository implements an independent uv package, pinned SDK/models, native Pipeline, same-frame observation, pure meal decisions, Windows experimental entrypoints, cancellation/deadlines/leases/quarantine and run evidence. The CLI exposes both `run-single-delivery` and experimental `run-round-1-1`; the old statement that only single_delivery exists is obsolete. Doctor has the separate `preflight` goal and cannot prove meal success.

Linux native/image/pure-data regressions support the pilot’s offline contracts. The earlier read-only Windows probe and ineffective click are described below. Later notes claim wider round/stage coverage, but no reconciled current-version run/evidence package establishes those claims here. Windows input/release, complete real delivery, passing rounds and upgrades therefore remain **unaccepted**, rather than being inferred from command exposure or historical prose. W-series checks remain unchanged.

Initial sources are user-provided exploration/audit images from 2026-11-19. [Resource provenance](../src/maa_starrail/assets/provenance.json) and [sample manifest](../tests/fixtures/manifest.json) record names/hashes/crops; runtime needs no parent/archive. Client/activity versions were not supplied, so compatibility with the current game is unknown.

## Initial observed material

| Observation | Direct source | Consequence |
|---|---|---|
| 1-1 target revenue is 400 | kitchen_step22 | Also match the selected 1-1 icon; target score alone is not passing |
| Restock R, tofu E, exit restock R | kitchen_step23–25 | One key per recognized prompt, followed by next-state recognition |
| Tutorial explains patience before tofu delivery | kitchen_step26–28 | Tutorial feeding is not formal meal completion |
| Preparation area holds three desserts | kitchen_step29 | Old two-slot report is not the capacity model; pilot delivers one recognized item |
| Existing parfait must be clicked into preparation area | kitchen_step30–31, audit1 | Click production plate only after this prompt, then confirm state; no fixed four-second success rule |
| Four instruction pages, final close button | kitchen_step32–35, audit5–7 | Recognize each page; observed arrow about (1840,510), not old (1820,450) |
| Orders vary in size/location | audit12, audit26 | Two real templates; target box centers; non-match is not completion |
| Four large-order centers about 513/920/1327/1734 | audit26 | About 407-pixel spacing, not old 460 |
| Deliverable item is on wooden counter | audit26 | Template center about (696,680); old (360,630) was empty; relocate each run |
| Revenue follows all requirements in the order | kitchen_step35 | Parfait icon disappearance alone is insufficient; tofu requirement and actual revenue must confirm |
| Audit ends in challenge failure, 30/400 | audit38, kitchen_step38 | Three products, macro end or activity-page return do not prove a clear |
| screen_VICTORY.png actually shows restock tutorial | Manual original-image review | Filename cannot label success |
| StarRail.exe requests requireAdministrator | 2026-11-20 Get-ProcessTimes-related probe: game High, DSH host Low/Medium; Seize click SDK success but unchanged nav-01 frames | Reject lower-integrity hosts; elevate once; SDK success is not accepted input |

The initial material has no verifiable complete successful-delivery sequence, passing settlement, upgrade effect or actual release evidence. Historical 185/495 values and “100% production success” remain claims/calculations, not acceptance.

## Minimal contracts and counterexamples

| Interface/case | Implementation and limit |
|---|---|
| Observation | ID/time/scene/actual revenue/boxes/unknowns from one supplied BGR frame; native recognizers share it |
| Intent | Source frame, endpoints, two-second validity and expected change; SDK return does not mark game acceptance |
| Execution / Reader / Budget | Keep native action_id/success separate from business confirmation; Reader takes node/image and returns native detail without recapture; Budget supplies current monotonic deadline/cancel latch, not recovery |
| OrderState | Only after parfait leaves its slot and corresponding icon disappears may remaining tofu at that position be served; input counts do not update inventory |
| No customer / mode animation | Wait at most five seconds for known operating observations without input, then NeedsAgent |
| Empty slot / wrong order / unknown inventory | No delivery intent; the initial slice does not invent missing recipe steps |
| Full tray / unknown production | Initial slice handles recognized finished items, not unknown intermediates; later experimental production does not establish complete capacity/production acceptance |
| Source remains / unconfirmed delivery | Confirm for at most three seconds without repeated drag, then exit with reason |
| Stale frame / expired intent / replaced customer | A prior frame cannot prove its own action; reject expiry and stop on order reappearance; position is not permanent identity |
| Recovery leaf / post_stop Succeeded | Still evaluate business candidate, error, cancellation, deadline and release; native contracts pin 5.16.1 |
| Cancellation/expiry before commit | Uncertain release first, then cancellation, timeout, business candidate; commit once |
| Stop/release failure | No further business input; retain Quarantined and ownership |
| Crash / old lock / recovery | No automatic takeover; cross-process budgets/checkpoint recovery unimplemented; restart cannot refresh the original task |
| Missing Workspace adapter | Reject configuration; another independent lock cannot impersonate existing M7A/gdesk exclusion |

Ordinary UI recognition/order/error exits belong to Pipeline. Short Custom input uses Context.run_action within the current task, never same-Tasker queue/self-wait. Memory-controller tests exercise R/E/R and subsequent click/drag/page transitions, not real acceptance.

The host binds one Win32 ScreenDC/Seize controller and checks foreground, client area, interactive desktop and HWND/PID/creation time/exe without activating/switching targets. Standalone configuration explicitly confirms no competing automation; its lease cannot constrain nonparticipants. Privilege, DPI, live capture freshness and release still need Windows evidence; H-06/W remain open.

## Samples and thresholds

The 31 UID-masked images are WebP quality=90 with real layout/coordinates, reviewed test material rather than original lossless screenshots. Templates crop non-account regions of original PNGs. Clock templates mask rotating hands and cover yellow/red states.

Revenue OCR uses the fixed score ROI only in a known operating scene and requires complete `digits/400` with confidence at least 0.9. PP-OCRv4 read the slash as `1` in actual 30/400 material; that alias is allowed only before the fixed 400 suffix, never to infer revenue or reuse a prior value. Multidigit positive samples remain missing; other digits can misread. Real before/after 185-like images and similar negatives are needed before field acceptance.

Typical template thresholds: UI 0.93, tofu inventory 0.86, mode/masked clock 0.8. These calibrate only existing material. Uncovered animation, occlusion, third size, quality, language or version may reject. Full empty-slot/production/inventory-count/time/upgrade recognition remains unaccepted.

## Historical pilot experiment and next gate

The initial batch completed no accepted Windows input experiment. Read-only preflight on 2026-11-20 passed window identity, raw 1920×1080 frame and test-account-4 UID. One supervised click left the screen unchanged with game High and host lower, consistent with UIPI filtering. Integrity preflight and one-time elevation were added and tested offline; accepted input remained to be demonstrated.

Offline fixes addressed rotating clock hands, small/large order confusion, mode-transition particles and OCR separator errors, with real samples or contracts. Default tests have no desktop side effects.

`--max-actions 1` sends at most one recognized action and stops after a known subsequent state or timeout, retaining NeedsAgent. preflight.png and a fresh post_stop.png support before/after review; post_stop is not meal-goal evidence. A completed meal’s goal image comes from the observation frame that triggered its goal decision.

An explicitly synthetic observation test exercises two native actions, source frames, journal and goal saving with a memory controller. It proves interfaces/control flow, not actual delivery or multidigit OCR.

If gameplay is explicitly resumed, first doctor, then W-03 reversible input/focus rejection/F8/Ctrl+C/stop/release, then a full order from an operating 1-1 screen with an existing item. Preserve actions, frames and revenue; target the earliest unconfirmed transition instead of extending macros/retrying whole stages.

## Later historical operating notes — unaccepted coverage claims

The following notes existed alongside the single-slice account in the reviewed baseline. Coordinates, tuning values, labels and reported results are retained as historical candidates for investigation. They are **not current calibration, a runnable acceptance checklist, or authorization to resume**. The broader 1-1 through 4-3 claims require versioned run evidence before they can change acceptance status.

Game launch/account switching belongs to an explicitly selected external launcher, such as M7A’s game task, not the core package. The historical [launch script](../scripts/launch_starrail.ps1) accepts `-Uid` and `-M7ADir`; account preparation/high-integrity launch and any multi-account or UAC-free host orchestration remain external, not automatic core behavior.

Historical setup first inspected remaining processes:

```powershell
Get-Process StarRail -ErrorAction SilentlyContinue | Select-Object Name, Id
```

It then obtained the Unity rendering HWND and updated `.local/pilot.json`. The recorded warning is to enumerate `UnityWndClass`, not use Get-Process MainWindowHandle, which may identify a changing loader/outer window. Verify the selected target rather than blindly copying the example handle.

```powershell
# At High integrity, enumerate the UnityWndClass rendering window
uv run --frozen python -c "
import ctypes, ctypes.wintypes as wt, json
user = ctypes.WinDLL('user32')
result = []
CB = ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
def enum_cb(hwnd, lp):
    buf = ctypes.create_unicode_buffer(256)
    user.GetClassNameW(hwnd, buf, 256)
    if 'Unity' in buf.value:
        result.append((hwnd, buf.value))
    return True
user.EnumWindows(CB(enum_cb), 0)
print(json.dumps(result))
"
# Example: [[6619436, "UnityWndClass"]]
# Write the verified target handle to the hwnd field in .local/pilot.json
```

Run doctor to verify window, dimensions and UID before any bounded experiment. The notes assume raw 1920×1080 on an accessible high-integrity `WinSta0\Default` desktop, including when launched through `--elevate`.

### Historical navigation coordinates

- World → phone: Esc (27); `旅情事记` [1380,495]; `剧场版绒绒号：欢闹厨房` [130,580]; `前往参与` [1600,985]; `传送` [1650,975].
- After arrival: hold W (87) about 0.8 s, then F (70) at counter; comic-unlock `完成` [960,860].
- `开始营业` [1548,756]; if `当前还有可升级的项目，是否开始本次经营？` appears, `直接经营` [750,672].
- Historical notes say uncleared accounts select 1-1 through ReadySelected + ReadyButton; cleared accounts advance to 1-2 with `目标营业额 800`. This is not a reusable account-independent guarantee.

### Historical round command and tuning

```powershell
uv run --frozen maa-starrail doctor --config .local/pilot.json
uv run --frozen maa-starrail run-round-1-1 --config .local/pilot.json
uv run --frozen maa-starrail run-round-1-1 --config .local/pilot.json --stir-ms 1600 --fruit-clicks 1 --max-actions 200
```

The notes describe default use for 1-1/1-2 and broader 1-1–4-3 coverage. `--stir-ms` reflects mixer timing: level 1 about 2200, level 2 about 1800, level 3 suggested 1750–1800, maximum about 1600–1650 ms. Level 3 at 1600 may require a second stir. `--fruit-clicks` records strawberry/blueberry picks: levels 1–2 use 3, level 3 uses 1. These values remain historical tuning observations.

Reported implementation/strategy details:

- Special dishes `豆豆豆`, `球球球`, `马哈鱼`, `豆鱼豆`, `马踏冰豆`: one-/two-box orders, counter-product recognition and key sequences `make_doudoudou`, `make_qiuqiuqiu`, `make_yuyuyu`, `make_douyudou`, `make_matabingdou`.
- Prioritize low remaining patience using the left customer bar; below 0.35 bypass batching. Ties prefer orders with one item remaining. FeverMode serves without production. With no orders, preproduce at most one parfait to preserve three output slots. auto_restock skips restocking but must not block manual bake_taiyaki (grill levels 1–2 still need it). parfait_orders permits occupied < 3 to avoid deadlock with two extra products.
- Lobby `开始营业` / `进入剧情` about [1524,675]; preparation `开始营业` and comic `完成` [960,925]; shop `升级` [1034,534].
- Post-chapter drawing: three horizontal sweeps over [500..1400,450..580], then `完成` [960,925]. Story skip [1454,52], confirm [1167,669], first choose [1410,675] when options exist.
- `神人点评` ninth reply [1410,806], `返回` [1421,889]; `限时奖励` → `甜品之神` [1739,956], close reward popup [960,790].
- First tutorials: 1-1 hold 1 about 2.5 s, R restock, three strawberry/blueberry picks; 2-1 drag cooked taiyaki [145,610] → [710,410]; 3-1 page three recipe screens at [1840,470], `关闭` [960,889], then assemble `盘+3糕点+二维马` and drag [990,860] → [1125,400]; 4-1 initial/restart `火爆` bubble closes at [960,540].
- Reported chapter 3–4 upgrade order by coins: fruit basket level 3 → plate maximum → mixer maximum → grill maximum → pastry machine maximum.
- Reported 4-3 special stage: no countdown, Score 18888 identifies operation; `--max-actions 55` allegedly completes normal orders and first three-basket whole-tray order at 16606/18888. Later manual drags of grill [280,620], mixer [140,820], ice-cream plate [400,820], plate [710,820], `二维马` sign [1250,800], cat [1730,620] and board [150,350] to [690,320] were claimed to yield 36866/18888 settlement. These are unreconciled historical claims, not acceptance for this code revision.

The stated round result contract was result.json `outcome == "Succeeded"`, `reason == "round_1_1_victory_confirmed"`, `released == true`, plus a matching current-run goal.png showing passing victory. The existence of this condition in prose or code does not prove such evidence was produced. Review an actual complete run and its version/target/release timeline before closing any Windows gate.
