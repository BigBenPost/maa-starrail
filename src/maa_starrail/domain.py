"""Pure single-order decisions; observations never imply action acceptance."""

from dataclasses import dataclass, replace
from enum import StrEnum


class Outcome(StrEnum):
    SUCCEEDED = "Succeeded"
    BLOCKED = "Blocked"
    NEEDS_AGENT = "NeedsAgent"
    FAILED = "Failed"
    CANCELLED = "Cancelled"
    TIMED_OUT = "TimedOut"
    QUARANTINED = "Quarantined"


@dataclass(frozen=True)
class Box:
    x: int
    y: int
    w: int
    h: int

    @property
    def center(self) -> tuple[int, int]:
        return self.x + self.w // 2, self.y + self.h // 2


@dataclass(frozen=True)
class Observation:
    frame_id: str
    captured_at: float
    scene: str
    score: int | None
    products: tuple[Box, ...] = ()
    parfait_orders: tuple[Box, ...] = ()
    tofu_orders: tuple[Box, ...] = ()
    tofu_stock: tuple[Box, ...] = ()
    taiyaki_orders: tuple[Box, ...] = ()
    taiyaki_stock: tuple[Box, ...] = ()
    doudoudou_orders: tuple[Box, ...] = ()
    qiuqiuqiu_orders: tuple[Box, ...] = ()
    yuyuyu_orders: tuple[Box, ...] = ()
    douyudou_orders: tuple[Box, ...] = ()
    matabingdou_orders: tuple[Box, ...] = ()
    strawberry_orders: tuple[Box, ...] = ()
    blueberry_orders: tuple[Box, ...] = ()
    tofu_bowl_orders: tuple[Box, ...] = ()
    doudoudou_products: tuple[Box, ...] = ()
    yuyuyu_products: tuple[Box, ...] = ()
    qiuqiuqiu_products: tuple[Box, ...] = ()
    douyudou_products: tuple[Box, ...] = ()
    matabingdou_products: tuple[Box, ...] = ()
    making_mode: bool = False
    unknown: tuple[str, ...] = ()
    target_score: int | None = None
    ice_cream_ready: bool = False
    auto_restock: bool = False
    fever_mode: bool = False
    customer_patience: tuple[tuple[int, float], ...] = ()


@dataclass(frozen=True)
class Intent:
    frame_id: str
    kind: str
    begin: tuple[int, int]
    end: tuple[int, int]
    expires_at: float
    expected: str


@dataclass(frozen=True)
class OrderState:
    phase: str = "select"
    target_x: int | None = None
    source: Box | None = None
    baseline_score: int | None = None
    pending_until: float = 0
    source_frame: str | None = None


@dataclass(frozen=True)
class Decision:
    state: OrderState
    intent: Intent | None = None
    outcome: Outcome | None = None
    reason: str = "observing"


def near(box: Box, x: int) -> bool:
    return abs(box.center[0] - x) <= 45


def decide(obs: Observation, state: OrderState, now: float) -> Decision:
    """Deliver one visible parfait+tofu order, without creating food or retrying drags."""
    if now < obs.captured_at or now - obs.captured_at > 2:
        return Decision(state, outcome=Outcome.NEEDS_AGENT, reason="stale_observation")
    if obs.scene == "failed":
        return Decision(state, outcome=Outcome.FAILED, reason="challenge_failed")
    if obs.scene != "business":
        return Decision(state, outcome=Outcome.NEEDS_AGENT, reason="incomplete_observation")
    if state.phase == "select":
        if not state.pending_until:
            state = replace(state, pending_until=now + 8)
        if obs.unknown or obs.score is None or not obs.making_mode:
            if now < state.pending_until:
                return Decision(state, reason="awaiting_stable_business_frame")
            return Decision(state, outcome=Outcome.NEEDS_AGENT, reason="incomplete_observation")
    elif obs.unknown or obs.score is None or not obs.making_mode:
        if now < state.pending_until:
            return Decision(state, reason="awaiting_game_confirmation")
        return Decision(state, outcome=Outcome.NEEDS_AGENT, reason="incomplete_observation")
    if state.baseline_score is not None and obs.score < state.baseline_score:
        return Decision(state, outcome=Outcome.NEEDS_AGENT, reason="score_regressed")
    if state.phase == "select":
        pairs = [(p, t) for p in obs.parfait_orders for t in obs.tofu_orders
                 if abs(p.center[0] - t.center[0]) < 35]
        if not pairs or not obs.products or not obs.tofu_stock:
            if now < state.pending_until:
                return Decision(state, reason="awaiting_prepared_order")
            return Decision(state, outcome=Outcome.NEEDS_AGENT, reason="prepared_order_unavailable")
        order, _ = min(pairs, key=lambda pair: pair[0].x)
        product = min(obs.products, key=lambda b: b.x)
        updated = OrderState("confirm_parfait", order.center[0], product, obs.score,
                             now + 3, obs.frame_id)
        return Decision(updated, Intent(obs.frame_id, "parfait", product.center, order.center,
                                         obs.captured_at + 2,
                                         "source disappears and same order loses parfait icon"))
    if obs.frame_id == state.source_frame:
        return Decision(state, reason="awaiting_new_frame")
    if state.target_x is None or state.source is None:
        return Decision(state, outcome=Outcome.FAILED, reason="invalid_order_state")
    parfait_present = any(near(b, state.target_x) for b in obs.parfait_orders)
    tofu = [b for b in obs.tofu_orders if near(b, state.target_x)]
    if state.phase == "confirm_parfait":
        source_present = any(near(b, state.source.center[0]) for b in obs.products)
        if not parfait_present and tofu and not source_present:
            if not obs.tofu_stock:
                return Decision(state, outcome=Outcome.NEEDS_AGENT, reason="tofu_unavailable")
            updated = replace(state, phase="confirm_order", pending_until=now + 3,
                              source_frame=obs.frame_id)
            return Decision(updated, Intent(obs.frame_id, "tofu", obs.tofu_stock[0].center,
                                             tofu[0].center, obs.captured_at + 2,
                                             "same order disappears and observed score increases"))
    elif state.phase == "confirm_order":
        if not parfait_present and not tofu and obs.score > state.baseline_score:
            return Decision(state, outcome=Outcome.SUCCEEDED, reason="order_and_revenue_confirmed")
        if parfait_present:
            return Decision(state, outcome=Outcome.NEEDS_AGENT, reason="customer_changed")
    else:
        return Decision(state, outcome=Outcome.FAILED, reason="invalid_order_phase")
    if now >= state.pending_until:
        return Decision(state, outcome=Outcome.NEEDS_AGENT, reason="delivery_not_confirmed")
    return Decision(state, reason="awaiting_game_confirmation")


def final_outcome(candidate: Outcome, *, cancelled: bool, expired: bool,
                  released: bool) -> Outcome:
    if not released:
        return Outcome.QUARANTINED
    if cancelled:
        return Outcome.CANCELLED
    if expired:
        return Outcome.TIMED_OUT
    return candidate


@dataclass(frozen=True)
class RoundState:
    ingredients_ready: bool = False
    parfaits_stocked: int = 0
    best_score: int | None = None
    initial_score: int | None = None
    pending_until: float = 0
    last_action_frame: str | None = None
    target_score: int | None = None
    taiyaki_baking_until: float = 0
    last_make_occupied: int | None = None
    stuck_make_streak: int = 0


@dataclass(frozen=True)
class RoundAction:
    frame_id: str
    kind: str
    begin: tuple[int, int] | None = None
    end: tuple[int, int] | None = None
    intent_kind: str | None = None


@dataclass(frozen=True)
class RoundDecision:
    state: RoundState
    action: RoundAction | None = None
    outcome: Outcome | None = None
    reason: str = "observing"


def decide_round(obs: Observation, state: RoundState, now: float) -> RoundDecision:
    """Drive a complete 1-1 round to >=400 and settlement without blind fixed sleeps."""
    if now < obs.captured_at or now - obs.captured_at > 2:
        return RoundDecision(state, outcome=Outcome.NEEDS_AGENT, reason="stale_observation")
    if obs.scene == "victory":
        return RoundDecision(state, outcome=Outcome.SUCCEEDED, reason="round_1_1_victory_confirmed")
    if obs.scene == "failed":
        return RoundDecision(state, outcome=Outcome.FAILED, reason="challenge_failed")
    if obs.scene != "business":
        if state.pending_until and now < state.pending_until:
            return RoundDecision(state, reason="awaiting_round_transition")
        return RoundDecision(state, outcome=Outcome.NEEDS_AGENT, reason="incomplete_observation")
    if not state.pending_until:
        state = replace(state, pending_until=now + 8)
    if obs.unknown or obs.score is None:
        if now < state.pending_until:
            return RoundDecision(state, reason="awaiting_stable_business_frame")
        return RoundDecision(state, outcome=Outcome.NEEDS_AGENT, reason="incomplete_observation")
    initial = obs.score if state.initial_score is None else state.initial_score
    best = obs.score if state.best_score is None else max(state.best_score, obs.score)
    target_score = obs.target_score or state.target_score or 400
    state = replace(state, initial_score=initial, best_score=best, target_score=target_score)
    if obs.frame_id == state.last_action_frame:
        return RoundDecision(state, reason="awaiting_new_frame")
    if not obs.making_mode and not obs.fever_mode:
        next_state = replace(state, pending_until=now + 3, last_action_frame=obs.frame_id)
        return RoundDecision(next_state, RoundAction(obs.frame_id, "exit_restock"),
                             reason="exiting_restock_mode")
    for raw_kind, raw_src, raw_orders in (
        ("strawberry", (1430, 840), obs.strawberry_orders),
        ("blueberry", (1720, 840), obs.blueberry_orders),
        ("tofu_bowl", (1430, 560), obs.tofu_bowl_orders),
    ):
        if raw_orders:
            next_state = replace(state, pending_until=now + 3, last_action_frame=obs.frame_id,
                                 last_make_occupied=None, stuck_make_streak=0)
            return RoundDecision(next_state, RoundAction(obs.frame_id, "swipe", raw_src, raw_orders[0].center, raw_kind),
                                 reason=f"delivering_{raw_kind}")
    # Prioritize completing customers with the fewest remaining items (e.g. 1 item left),
    # breaking ties left-to-right so older orders finish before timing out.
    all_orders = (
        obs.parfait_orders + obs.tofu_orders + obs.taiyaki_orders
        + obs.doudoudou_orders + obs.qiuqiuqiu_orders + obs.yuyuyu_orders + obs.douyudou_orders + obs.matabingdou_orders
    )
    candidates = []
    if obs.products:
        src = min(obs.products, key=lambda b: b.x).center
        for t in obs.parfait_orders:
            candidates.append(("parfait", src, t))
    if obs.doudoudou_products:
        src = min(obs.doudoudou_products, key=lambda b: b.x).center
        for t in obs.doudoudou_orders:
            candidates.append(("doudoudou", src, t))
    if obs.yuyuyu_products:
        src = min(obs.yuyuyu_products, key=lambda b: b.x).center
        for t in obs.yuyuyu_orders:
            candidates.append(("yuyuyu", src, t))
    if obs.qiuqiuqiu_products:
        src = min(obs.qiuqiuqiu_products, key=lambda b: b.x).center
        for t in obs.qiuqiuqiu_orders:
            candidates.append(("qiuqiuqiu", src, t))
    if obs.douyudou_products:
        src = min(obs.douyudou_products, key=lambda b: b.x).center
        for t in obs.douyudou_orders:
            candidates.append(("douyudou", src, t))
    if obs.matabingdou_products:
        src = min(obs.matabingdou_products, key=lambda b: b.x).center
        for t in obs.matabingdou_orders:
            candidates.append(("matabingdou", src, t))
    if obs.tofu_stock:
        src = obs.tofu_stock[0].center
        for t in obs.tofu_orders:
            candidates.append(("tofu", src, t))
    if obs.taiyaki_stock and now >= state.taiyaki_baking_until:
        src = obs.taiyaki_stock[0].center
        for t in obs.taiyaki_orders:
            candidates.append(("taiyaki", src, t))
    if candidates:
        def _patience_for(cx: int) -> float:
            best_p, best_d = 0.5, 60
            for px, p in obs.customer_patience:
                d = abs(px - cx)
                if d < best_d:
                    best_d, best_p = d, p
            return best_p

        def _rank(item):
            kind, _, target = item
            cluster = [o for o in all_orders if abs(o.center[0] - target.center[0]) < 60]
            rem = len(cluster)
            customer_x = min(o.center[0] for o in cluster)
            p = _patience_for(customer_x)
            tier = 0 if p < 0.35 else (1 if p < 0.55 else 2)
            kind_rank = 1 if kind in ("tofu", "taiyaki") else 0
            return (tier, round(p, 1) if tier == 0 else 0.0, rem, round(p, 2), customer_x, kind_rank)
        best = min(candidates, key=_rank)
        kind, src, target = best
        cluster = [o for o in all_orders if abs(o.center[0] - target.center[0]) < 60]
        rem = len(cluster)
        best_p = _patience_for(min(o.center[0] for o in cluster))
        has_special_need = (
            (bool(obs.doudoudou_orders) and not obs.doudoudou_products)
            or (bool(obs.yuyuyu_orders) and not obs.yuyuyu_products and len(obs.taiyaki_stock) >= 3 and now >= state.taiyaki_baking_until)
            or (bool(obs.douyudou_orders) and not obs.douyudou_products and bool(obs.taiyaki_stock) and bool(obs.tofu_stock) and now >= state.taiyaki_baking_until)
            or (bool(obs.qiuqiuqiu_orders) and not obs.qiuqiuqiu_products)
            or (bool(obs.matabingdou_orders) and not obs.matabingdou_products and bool(obs.tofu_stock) and obs.ice_cream_ready)
        )
        occupied_now = (
            len(obs.products) + len(obs.doudoudou_products)
            + len(obs.yuyuyu_products) + len(obs.qiuqiuqiu_products)
            + len(obs.douyudou_products) + len(obs.matabingdou_products)
        )
        if rem == 1 or obs.fever_mode or best_p < 0.35 or not (has_special_need and occupied_now < 3):
            reason = f"delivering_{kind}_to_complete_order" if rem == 1 else f"delivering_{kind}"
            next_state = replace(
                state,
                pending_until=now + 3,
                last_action_frame=obs.frame_id,
                last_make_occupied=None,
                stuck_make_streak=0,
            )
            return RoundDecision(
                next_state,
                RoundAction(obs.frame_id, "swipe", src, target.center, kind),
                reason=reason,
            )
    if obs.fever_mode:
        next_state = replace(state, pending_until=now + 3)
        return RoundDecision(next_state, reason="fever_observing")
    if (obs.taiyaki_orders or target_score >= 1200) and not obs.taiyaki_stock and now >= state.taiyaki_baking_until:
        next_state = replace(state, taiyaki_baking_until=now + 9.0, pending_until=now + 3,
                             last_action_frame=obs.frame_id)
        return RoundDecision(next_state, RoundAction(obs.frame_id, "bake_taiyaki"),
                             reason="baking_taiyaki")
    need_doudoudou = bool(obs.doudoudou_orders) and not obs.doudoudou_products
    need_qiuqiuqiu = bool(obs.qiuqiuqiu_orders) and not obs.qiuqiuqiu_products
    need_yuyuyu = bool(obs.yuyuyu_orders) and not obs.yuyuyu_products
    need_douyudou = bool(obs.douyudou_orders) and not obs.douyudou_products
    need_matabingdou = bool(obs.matabingdou_orders) and not obs.matabingdou_products
    occupied = (
        len(obs.products) + len(obs.doudoudou_products)
        + len(obs.yuyuyu_products) + len(obs.qiuqiuqiu_products)
        + len(obs.douyudou_products) + len(obs.matabingdou_products)
    )
    for kind, prods, orders in (
        ("douyudou", obs.douyudou_products, obs.douyudou_orders),
        ("matabingdou", obs.matabingdou_products, obs.matabingdou_orders),
        ("doudoudou", obs.doudoudou_products, obs.doudoudou_orders),
        ("yuyuyu", obs.yuyuyu_products, obs.yuyuyu_orders),
        ("qiuqiuqiu", obs.qiuqiuqiu_products, obs.qiuqiuqiu_orders),
        ("parfait", obs.products, obs.parfait_orders),
    ):
        if prods and not orders and occupied >= 3:
            next_state = replace(state, pending_until=now + 3, last_action_frame=obs.frame_id,
                                 last_make_occupied=None, stuck_make_streak=0)
            return RoundDecision(next_state, RoundAction(obs.frame_id, "swipe", prods[0].center, (1720, 900), f"trash_{kind}"),
                                 reason=f"trashing_unwanted_{kind}")
    streak = 0
    if state.last_make_occupied is not None and occupied <= state.last_make_occupied:
        streak = state.stuck_make_streak + 1
    if streak >= 2:
        next_state = replace(state, pending_until=now + 3, last_action_frame=obs.frame_id,
                             last_make_occupied=None, stuck_make_streak=0)
        return RoundDecision(next_state, RoundAction(obs.frame_id, "trash_prep"),
                             reason="clearing_stuck_prep_plate")
    state = replace(state, stuck_make_streak=streak)
    max_special = 3 if target_score >= 5100 else 2
    if not obs.auto_restock and need_doudoudou and len(obs.tofu_stock) < 2:
        next_state = replace(state, ingredients_ready=True, parfaits_stocked=3 if target_score >= 1200 else 2,
                             pending_until=now + 3, last_action_frame=obs.frame_id)
        return RoundDecision(next_state, RoundAction(obs.frame_id, "restock_all"),
                             reason="restocking_ingredients")
    if need_doudoudou and occupied < max_special:
        next_state = replace(state, pending_until=now + 3, last_action_frame=obs.frame_id,
                             last_make_occupied=occupied)
        return RoundDecision(next_state, RoundAction(obs.frame_id, "make_doudoudou"),
                             reason="making_doudoudou")
    if need_yuyuyu and len(obs.taiyaki_stock) >= 3 and now >= state.taiyaki_baking_until and occupied < max_special:
        next_state = replace(state, pending_until=now + 3, last_action_frame=obs.frame_id,
                             last_make_occupied=occupied)
        return RoundDecision(next_state, RoundAction(obs.frame_id, "make_yuyuyu"),
                             reason="making_yuyuyu")
    if need_douyudou and obs.taiyaki_stock and obs.tofu_stock and now >= state.taiyaki_baking_until and occupied < max_special:
        next_state = replace(state, pending_until=now + 3, last_action_frame=obs.frame_id,
                             last_make_occupied=occupied)
        return RoundDecision(next_state, RoundAction(obs.frame_id, "make_douyudou"),
                             reason="making_douyudou")
    if need_matabingdou and obs.tofu_stock and obs.ice_cream_ready and occupied < max_special:
        next_state = replace(state, pending_until=now + 3, last_action_frame=obs.frame_id,
                             last_make_occupied=occupied)
        return RoundDecision(next_state, RoundAction(obs.frame_id, "make_matabingdou"),
                             reason="making_matabingdou")
    if (need_yuyuyu and len(obs.taiyaki_stock) < 3 or need_douyudou and not obs.taiyaki_stock) and now >= state.taiyaki_baking_until:
        next_state = replace(state, taiyaki_baking_until=now + 9.0, pending_until=now + 3,
                             last_action_frame=obs.frame_id)
        return RoundDecision(next_state, RoundAction(obs.frame_id, "bake_taiyaki"),
                             reason="baking_taiyaki")
    if need_qiuqiuqiu and occupied < max_special:
        kind = "assemble_qiuqiuqiu" if obs.ice_cream_ready else "make_qiuqiuqiu"
        next_state = replace(state, pending_until=now + 3,
                             last_action_frame=obs.frame_id, last_make_occupied=occupied)
        return RoundDecision(next_state, RoundAction(obs.frame_id, kind),
                             reason="making_qiuqiuqiu")
    need_tofu = bool(obs.tofu_orders or obs.score < target_score)
    need_parfait = (bool(obs.parfait_orders) and occupied < 3) or (not all_orders and occupied == 0 and obs.score < target_score)
    if not obs.auto_restock and ((need_tofu and not obs.tofu_stock) or (need_parfait and not state.ingredients_ready)):
        next_state = replace(state, ingredients_ready=True, parfaits_stocked=3 if target_score >= 1200 else 2,
                             pending_until=now + 3, last_action_frame=obs.frame_id)
        return RoundDecision(next_state, RoundAction(obs.frame_id, "restock_all"),
                             reason="restocking_ingredients")
    if need_parfait:
        remaining = max(0, state.parfaits_stocked - 1)
        next_state = replace(state, ingredients_ready=remaining > 0, parfaits_stocked=remaining,
                             pending_until=now + 8, last_action_frame=obs.frame_id,
                             last_make_occupied=occupied)
        kind = "assemble_parfait" if obs.ice_cream_ready else "make_parfait"
        return RoundDecision(next_state, RoundAction(obs.frame_id, kind),
                             reason="making_parfait")
    next_state = replace(state, pending_until=now + 8)
    return RoundDecision(next_state, reason="awaiting_round_end" if obs.score >= target_score else "observing")
