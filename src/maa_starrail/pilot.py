"""Small MAA callbacks; ordinary tutorial progression stays in Pipeline resources."""

from dataclasses import asdict
import json
import time

import cv2
from maa.custom_action import CustomAction
from maa.custom_recognition import CustomRecognition

from .domain import OrderState, Outcome, RoundState, decide, decide_round
from .native import _fast_template_match, _load_template_specs, check_identity, observe, validate_frame


class PilotState:
    def __init__(self, uid, budget, journal, guard, max_actions=16, goal="single_delivery",
                 stir_ms=4200, fruit_clicks=3):
        self.uid, self.budget, self.journal, self.guard = uid, budget, journal, guard
        self.goal = goal
        self.stir_ms = stir_ms
        self.fruit_clicks = fruit_clicks
        self.order = OrderState()
        self.round_state = RoundState()
        self.candidate = Outcome.NEEDS_AGENT
        self.reason = "no_business_proof"
        self.last_observation = None
        self.last_image = None
        self.seen_ui = set()
        self.error = None
        self.completed = False
        self.max_actions = max_actions
        self._templates = _load_template_specs()
        self.action_count = 0
        self.goal_evidence = None

    def terminal(self, context, outcome, reason):
        if not self.completed:
            self.candidate, self.reason, self.completed = outcome, reason, True
            self.journal.event("candidate", outcome=outcome, reason=reason)
        if not context.override_pipeline({"Business": {"next": ["End"]}}):
            raise RuntimeError("cannot route terminal Pipeline")

    def gate(self):
        self.budget.check()
        if self.error:
            raise RuntimeError(self.error)
        self.guard.check()


class KitchenRecognition(CustomRecognition):
    def __init__(self, state):
        super().__init__()
        self.state = state

    def analyze(self, context, argv):
        state = self.state
        try:
            state.gate()
            validate_frame(argv.image)
            def read(name, image):
                spec = state._templates.get(name)
                if spec is not None:
                    return _fast_template_match(spec[0], spec[1], image)
                result = context.run_recognition(name, image)
                if result is None:
                    raise RuntimeError(f"recognition unavailable: {name}")
                return result
            if state.last_observation is None or state.action_count % 8 == 0:
                if not check_identity(read, argv.image, state.uid):
                    return None
            prev = state.last_observation
            cached_score = None
            if prev is not None and prev.score is not None and prev.target_score is not None and state.action_count % 4 != 0:
                cached_score = (prev.score, prev.target_score)
            obs = observe(read, argv.image, cached_score=cached_score)
            allowed = ("business", "victory") if state.goal == "round_1_1" else ("business",)
            if obs.scene not in allowed:
                return None
            state.last_observation = obs
            state.last_image = argv.image.copy()
            state.journal.event("observation", **asdict(obs))
            return self.AnalyzeResult((0, 0, 1920, 1080), {"frame_id": obs.frame_id})
        except Exception as error:
            state.error = state.error or str(error)
            return None


class GuardedUI(CustomAction):
    def __init__(self, state):
        super().__init__()
        self.state = state

    def run(self, context, argv):
        try:
            state = self.state
            state.gate()
            if state.action_count >= state.max_actions:
                state.terminal(context, Outcome.NEEDS_AGENT, "action_limit_reached")
                if not context.override_pipeline({argv.node_name: {"next": ["End"]}}):
                    raise RuntimeError("cannot end bounded input trial")
                return True
            if argv.node_name in state.seen_ui:
                raise RuntimeError("tutorial repeated without a confirmed forward transition")
            state.seen_ui.add(argv.node_name)
            operation = json.loads(argv.custom_action_param)
            state.journal.event("ui_action", node=argv.node_name, operation=operation)
            detail = context.run_action("NativeInput", pipeline_override={
                "NativeInput": {"recognition": "DirectHit", **operation,
                                "pre_delay": 0, "post_delay": 0}})
            if detail is None or not detail.success:
                raise RuntimeError("native UI action failed")
            state.action_count += 1
            return True
        except Exception as error:
            self.state.error = self.state.error or str(error)
            return False


def _run_native(context, state, operation, delay=0.0, wait=True):
    state.gate()
    ctrl = getattr(getattr(context, "tasker", None), "controller", None)
    if ctrl is not None and type(ctrl).__name__ == "Win32Controller":
        act = operation["action"]
        if act == "Swipe":
            bx, by = operation["begin"]
            ex, ey = operation["end"]
            job = ctrl.post_swipe(bx, by, ex, ey, operation["duration"])
        elif act == "ClickKey":
            job = ctrl.post_click_key(operation["key"])
        elif act == "Click":
            tx, ty = operation["target"]
            job = ctrl.post_click(tx, ty)
        elif act == "LongPress":
            tx, ty = operation["target"]
            ctrl.post_touch_down(0, tx, ty, 0).wait()
            time.sleep(operation["duration"] / 1000.0)
            job = ctrl.post_touch_up(0)
        else:
            job = None
        if job is not None:
            if wait:
                job.wait()
                if not job.succeeded:
                    raise RuntimeError("native action failed; acceptance unknown")
            if delay > 0:
                time.sleep(delay)
            return job
    result = context.run_action("NativeInput", pipeline_override={
        "NativeInput": {"recognition": "DirectHit", **operation,
                        "pre_delay": 0, "post_delay": 0}})
    if result is None or not result.success:
        raise RuntimeError("native action failed; acceptance unknown")
    if delay > 0:
        time.sleep(delay)
    return result


def _execute_round_action(context, state, action):
    if action.kind == "swipe":
        return _run_native(context, state, {
            "action": "Swipe", "begin": list(action.begin),
            "end": list(action.end), "duration": 150}, delay=0.15)
    if action.kind == "exit_restock":
        return _run_native(context, state, {"action": "ClickKey", "key": 82}, delay=0.45)
    if action.kind == "restock_all":
        for key, pause in ((82, 0.10), (51, 0.06), (52, 0.06), (69, 0.06), (82, 0.55)):
            result = _run_native(context, state, {"action": "ClickKey", "key": key}, delay=pause)
        return result
    if action.kind == "bake_taiyaki":
        for _ in range(3):
            result = _run_native(context, state, {"action": "ClickKey", "key": 81}, delay=0.10)
        return result
    if action.kind == "trash_prep":
        return _run_native(context, state, {
            "action": "Swipe", "begin": [940, 820], "end": [1720, 900], "duration": 200}, delay=0.10)
    if action.kind == "make_doudoudou":
        for key, pause in ((9, 0.14), (69, 0.11), (69, 0.11), (69, 0.11), (32, 0.12)):
            _run_native(context, state, {"action": "ClickKey", "key": key}, delay=pause)
        return _run_native(context, state, {"action": "Click", "target": [940, 870]}, delay=0.28)
    if action.kind == "make_yuyuyu":
        for key, pause in ((9, 0.15), (81, 0.18), (81, 0.18), (81, 0.18), (32, 0.15)):
            _run_native(context, state, {"action": "ClickKey", "key": key}, delay=pause)
        return _run_native(context, state, {"action": "Click", "target": [940, 870]}, delay=0.28)
    if action.kind == "make_douyudou":
        for key, pause in ((9, 0.15), (69, 0.12), (81, 0.16), (69, 0.12), (32, 0.15)):
            _run_native(context, state, {"action": "ClickKey", "key": key}, delay=pause)
        return _run_native(context, state, {"action": "Click", "target": [940, 870]}, delay=0.28)
    if action.kind == "make_matabingdou":
        for key, pause in ((9, 0.15), (69, 0.12), (50, 0.12), (32, 0.15)):
            _run_native(context, state, {"action": "ClickKey", "key": key}, delay=pause)
        return _run_native(context, state, {"action": "Click", "target": [940, 870]}, delay=0.28)
    if action.kind in ("make_qiuqiuqiu", "assemble_qiuqiuqiu"):
        if action.kind == "make_qiuqiuqiu":
            _run_native(context, state, {
                "action": "LongPress", "target": [75, 775], "duration": state.stir_ms}, delay=0.20)
            sequence = ((49, 0.09), (9, 0.12), (50, 0.09), (50, 0.09), (50, 0.09), (32, 0.10))
        else:
            sequence = ((9, 0.12), (50, 0.09), (50, 0.09), (50, 0.09), (32, 0.10))
        for key, pause in sequence:
            _run_native(context, state, {"action": "ClickKey", "key": key}, delay=pause, wait=False)
        return _run_native(context, state, {"action": "Click", "target": [940, 870]}, delay=0.22)
    if action.kind in ("make_parfait", "assemble_parfait"):
        fruits = ((51, 0.05),) * state.fruit_clicks + ((52, 0.05),) * state.fruit_clicks + ((32, 0.10),)
        if action.kind == "make_parfait":
            _run_native(context, state, {
                "action": "LongPress", "target": [75, 775], "duration": state.stir_ms}, delay=0.20)
            sequence = ((49, 0.09), (9, 0.09), (50, 0.09)) + fruits
        else:
            sequence = ((9, 0.09), (50, 0.09)) + fruits
        for key, pause in sequence:
            _run_native(context, state, {"action": "ClickKey", "key": key}, delay=pause, wait=False)
        return _run_native(context, state, {"action": "Click", "target": [940, 870]}, delay=0.22)
    raise RuntimeError(f"unsupported round action: {action.kind}")


class Serve(CustomAction):
    def __init__(self, state):
        super().__init__()
        self.state = state

    def _run_round(self, context, obs):
        state = self.state
        decision = decide_round(obs, state.round_state, time.monotonic())
        state.journal.event("decision", **asdict(decision))
        if decision.outcome:
            if decision.outcome == Outcome.SUCCEEDED:
                image = state.last_image
                if image is None or not cv2.imwrite(str(state.journal.root / "goal.png"), image):
                    raise OSError("goal image unavailable")
                state.goal_evidence = {
                    "frame_id": obs.frame_id, "image": "goal.png",
                    "score_before": decision.state.initial_score,
                    "score_after": decision.state.best_score,
                }
                state.journal.event("goal_confirmed", **state.goal_evidence)
            state.terminal(context, decision.outcome, decision.reason)
            return True
        if decision.action:
            if state.action_count >= state.max_actions:
                state.terminal(context, Outcome.NEEDS_AGENT, "action_limit_reached")
                return True
            if not cv2.imwrite(str(state.journal.root / f"{obs.frame_id}.jpg"), state.last_image,
                               [cv2.IMWRITE_JPEG_QUALITY, 80]):
                raise OSError("could not preserve pre-action evidence")
            result = _execute_round_action(context, state, decision.action)
            state.round_state = decision.state
            state.action_count += 1
            state.journal.event("action_submitted", frame_id=decision.action.frame_id,
                                action_id=getattr(result, "action_id", 0),
                                intent_kind=decision.action.intent_kind or decision.action.kind)
        else:
            state.round_state = decision.state
        return True

    def run(self, context, argv):
        state = self.state
        try:
            state.gate()
            obs = state.last_observation
            detail = argv.reco_detail.best_result.detail
            if isinstance(detail, str):
                detail = json.loads(detail)
            if obs is None or detail.get("frame_id") != obs.frame_id:
                raise RuntimeError("recognition provenance mismatch")
            if state.goal == "round_1_1":
                return self._run_round(context, obs)
            decision = decide(obs, state.order, time.monotonic())
            state.journal.event("decision", **asdict(decision))
            if decision.outcome:
                if decision.outcome == Outcome.SUCCEEDED:
                    image = state.last_image
                    if image is None or not cv2.imwrite(str(state.journal.root / "goal.png"), image):
                        raise OSError("goal image unavailable")
                    state.goal_evidence = {"frame_id": obs.frame_id, "image": "goal.png",
                                           "delivery_frame_id": state.order.source_frame,
                                           "score_before": state.order.baseline_score,
                                           "score_after": obs.score}
                    state.journal.event("goal_confirmed", **state.goal_evidence)
                state.terminal(context, decision.outcome, decision.reason)
            elif decision.intent:
                if state.action_count >= state.max_actions:
                    state.terminal(context, Outcome.NEEDS_AGENT, "action_limit_reached")
                    return True
                intent = decision.intent
                state.gate()
                if time.monotonic() >= intent.expires_at:
                    state.terminal(context, Outcome.NEEDS_AGENT, "intent_expired")
                    return True
                if not cv2.imwrite(str(state.journal.root / f"{obs.frame_id}.png"), state.last_image,
                               [cv2.IMWRITE_PNG_COMPRESSION, 1]):
                    raise OSError("could not preserve pre-action evidence")
                state.gate()
                if time.monotonic() >= intent.expires_at:
                    state.terminal(context, Outcome.NEEDS_AGENT, "intent_expired_during_evidence_write")
                    return True
                result = context.run_action("NativeInput", pipeline_override={
                    "NativeInput": {"recognition": "DirectHit", "action": "Swipe",
                                    "begin": list(intent.begin), "end": list(intent.end),
                                    "duration": 400, "pre_delay": 0, "post_delay": 0}})
                if result is None or not result.success:
                    raise RuntimeError("native delivery action failed; acceptance unknown")
                state.order = decision.state
                state.action_count += 1
                state.journal.event("action_submitted", frame_id=intent.frame_id,
                                    action_id=result.action_id, intent_kind=intent.kind)
            else:
                state.order = decision.state
            return True
        except Exception as error:
            state.error = state.error or str(error)
            return False


class Terminal(CustomAction):
    def __init__(self, state):
        super().__init__()
        self.state = state

    def run(self, context, argv):
        try:
            parameters = json.loads(argv.custom_action_param)
            self.state.terminal(context, Outcome(parameters["outcome"]), parameters["reason"])
            return True
        except Exception as error:
            self.state.error = self.state.error or str(error)
            return False


def register(resource, state):
    callbacks = [KitchenRecognition(state), GuardedUI(state), Serve(state), Terminal(state)]
    if not resource.register_custom_recognition("Kitchen", callbacks[0]):
        raise RuntimeError("Kitchen recognition registration failed")
    for name, callback in zip(("GuardedUI", "Serve", "Terminal"), callbacks[1:]):
        if not resource.register_custom_action(name, callback):
            raise RuntimeError(f"{name} action registration failed")
    return callbacks
