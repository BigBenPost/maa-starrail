from dataclasses import replace

import pytest

from maa_starrail.domain import (Box, Observation, OrderState, Outcome, RoundState,
                                 decide, decide_round, final_outcome)


def business(**patch):
    return replace(Observation("a", 10, "business", 30,
                   products=(Box(604, 624, 185, 112),),
                   parfait_orders=(Box(466, 247, 95, 75),),
                   tofu_orders=(Box(486, 400, 44, 45),),
                   tofu_stock=(Box(1325, 659, 51, 48),), making_mode=True), **patch)


def test_order_requires_both_components_and_observed_revenue():
    first = decide(business(), OrderState(), 10)
    assert first.intent.kind == "parfait"
    assert first.intent.begin == (696, 680)
    assert first.intent.end == (513, 284)
    assert first.outcome is None
    same = decide(business(frame_id="b", captured_at=10.5), first.state, 10.5)
    assert same.intent is None and same.outcome is None
    accepted = business(frame_id="c", captured_at=11, products=(), parfait_orders=())
    second = decide(accepted, first.state, 11)
    assert second.intent.kind == "tofu" and second.outcome is None
    gone = replace(accepted, frame_id="d", captured_at=12, tofu_orders=())
    assert decide(gone, second.state, 12).outcome is None
    animating = replace(gone, frame_id="d2", captured_at=12.2, score=None,
                        unknown=("score_unreadable",))
    mid = decide(animating, second.state, 12.2)
    assert mid.intent is None and mid.outcome is None
    paid = replace(gone, frame_id="e", captured_at=12.5, score=185)
    assert decide(paid, second.state, 12.5).outcome == Outcome.SUCCEEDED


def test_order_icon_disappearing_does_not_justify_second_drag_if_source_remains():
    first = decide(business(), OrderState(), 10)
    changed = business(frame_id="b", captured_at=11, parfait_orders=())
    assert decide(changed, first.state, 11).intent is None
    changed = replace(changed, frame_id="c", captured_at=13.1)
    end = decide(changed, first.state, 13.1)
    assert end.outcome == Outcome.NEEDS_AGENT
    assert end.intent is None


def test_wrong_order_does_not_receive_food():
    obs = business(tofu_orders=(Box(893, 400, 44, 45),))
    first = decide(obs, OrderState(), 10)
    assert first.intent is None
    end = decide(replace(obs, frame_id="b", captured_at=18.5), first.state, 18.5)
    assert end.outcome == Outcome.NEEDS_AGENT


@pytest.mark.parametrize("patch", [{"unknown": ("occluded",)}, {"products": ()},
                                    {"tofu_stock": ()}, {"score": None},
                                    {"making_mode": False}])
def test_incomplete_initial_frame_waits_boundedly_without_input(patch):
    obs = business(**patch)
    waiting = decide(obs, OrderState(), 10)
    assert waiting.intent is None and waiting.outcome is None
    end = decide(replace(obs, frame_id="b", captured_at=18.5), waiting.state, 18.5)
    assert end.intent is None and end.outcome == Outcome.NEEDS_AGENT


def test_stale_or_future_observation_is_not_actionable():
    for now in (9, 12.1):
        result = decide(business(), OrderState(), now)
        assert result.intent is None and result.reason == "stale_observation"


def test_same_source_frame_cannot_confirm_its_own_action():
    first = decide(business(), OrderState(), 10)
    impossible = business(products=(), parfait_orders=())
    assert decide(impossible, first.state, 10.5).intent is None


def test_partial_or_failed_round_never_counts_as_goal():
    for obs in (business(scene="failed"), business(scene="unknown")):
        result = decide(obs, OrderState(), 10)
        assert result.outcome != Outcome.SUCCEEDED and result.intent is None


@pytest.mark.parametrize("cancelled,expired,released,expected", [
    (False, False, True, Outcome.SUCCEEDED), (True, False, True, Outcome.CANCELLED),
    (False, True, True, Outcome.TIMED_OUT), (True, True, True, Outcome.CANCELLED),
    (True, True, False, Outcome.QUARANTINED)])
def test_sdk_success_cannot_override_stop_or_uncertain_release(cancelled, expired, released, expected):
    assert final_outcome(Outcome.SUCCEEDED, cancelled=cancelled, expired=expired,
                         released=released) == expected


def test_round_delivers_restocks_makes_and_reaches_victory():
    s = RoundState()
    d1 = decide_round(business(), s, 10)
    assert d1.action.kind == "swipe" and d1.action.intent_kind == "parfait"
    d2 = decide_round(business(frame_id="b", captured_at=11, products=(), parfait_orders=()), d1.state, 11)
    assert d2.action.kind == "swipe" and d2.action.intent_kind == "tofu"
    d3 = decide_round(business(frame_id="c", captured_at=12, score=185, products=(), tofu_stock=()),
                      d2.state, 12)
    assert d3.action.kind == "restock_all"
    d4 = decide_round(business(frame_id="d", captured_at=13, score=185, products=(), tofu_orders=()),
                      d3.state, 13)
    assert d4.action.kind == "make_parfait"
    d5 = decide_round(Observation("e", 14, "victory", None), d4.state, 14)
    assert d5.outcome == Outcome.SUCCEEDED and d5.state.best_score == 185


def test_round_exits_restock_mode_before_delivering():
    d = decide_round(business(making_mode=False), RoundState(), 10)
    assert d.action.kind == "exit_restock"


def test_round_waits_for_settlement_at_400_and_reports_failed():
    d_wait = decide_round(business(score=495, parfait_orders=(), tofu_orders=(),
                                   products=(Box(1, 1, 1, 1), Box(2, 2, 2, 2))), RoundState(), 10)
    assert d_wait.outcome is None and d_wait.action is None
    d_fail = decide_round(business(scene="failed"), d_wait.state, 11)
    assert d_fail.outcome == Outcome.FAILED


def test_round_prioritizes_completing_customer_with_fewest_remaining_orders():
    obs = business(
        parfait_orders=(Box(466, 247, 95, 75), Box(1273, 247, 95, 75)),
        tofu_orders=(Box(486, 400, 44, 45),),
    )
    d = decide_round(obs, RoundState(), 10)
    assert d.action.kind == "swipe" and d.action.intent_kind == "parfait"
    assert d.action.end == (1320, 284)
    assert d.reason == "delivering_parfait_to_complete_order"


def test_round_skips_restock_when_auto_restock_active():
    obs = business(parfait_orders=(), tofu_orders=(), products=(), tofu_stock=(), auto_restock=True)
    d = decide_round(obs, RoundState(), 10)
    assert d.action.kind == "make_parfait"


def test_round_makes_special_dish_before_serving_multi_item_customer():
    obs = business(
        douyudou_orders=(Box(465, 255, 85, 130),),
        parfait_orders=(Box(873, 247, 95, 75),),
        tofu_orders=(Box(865, 400, 44, 45),),
        taiyaki_stock=(Box(75, 615, 100, 70),),
    )
    d = decide_round(obs, RoundState(), 10)
    assert d.action.kind == "make_douyudou"


def test_round_prioritizes_low_patience_customer_first():
    obs = business(
        parfait_orders=(Box(466, 247, 95, 75), Box(1273, 247, 95, 75)),
        tofu_orders=(Box(1293, 400, 44, 45),),
        customer_patience=((513, 0.7), (1320, 0.08)),
    )
    d = decide_round(obs, RoundState(), 10)
    assert d.action.kind == "swipe" and d.action.intent_kind == "parfait"
    assert d.action.end == (1320, 284)


