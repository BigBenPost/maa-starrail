"""Explicit Windows pilot entry; SDK completion never establishes the business goal."""

from dataclasses import asdict
import re
import signal
import time
from uuid import uuid4

import cv2
from maa.controller import Win32Controller
from maa.define import MaaWin32InputMethodEnum, MaaWin32ScreencapMethodEnum
from maa.tasker import Tasker

from .domain import Outcome, final_outcome
from .lifecycle import Budget, ControlLease, Interrupted, Journal, wait_job
from .native import Reader, check_identity, configure_sdk, load_resource, validate_frame
from .models import resource_digest
from .pilot import PilotState, register
from .windows import WindowGuard, state_root


def cleanup(tasker, controller, *, may_have_input):
    """Stop and drain before posting releases; an uncertain queue stays quarantined."""
    try:
        if tasker is not None:
            wait_job(tasker.post_stop(), seconds=6)
            if tasker.running:
                return False
        if controller is not None and may_have_input:
            for key in (82, 69):
                wait_job(controller.post_key_up(key=key), seconds=2)
            wait_job(controller.post_touch_up(contact=0), seconds=2)
        return True
    except Exception:
        return False


def run(config, *, execute=False, max_actions=16, privilege=None, goal="single_delivery",
        stir_ms=4200, fruit_clicks=3):
    # No game operation is reachable before the explicit Windows and ownership checks.
    root = state_root()
    if execute and not config.isolated_desktop:
        raise ValueError("standalone input requires isolated_desktop=true; stop other automation first")
    run_id = uuid4().hex
    task_id = uuid4().hex
    journal = Journal(config.artifacts / "runs" / task_id / run_id)
    lease = ControlLease(root, run_id)
    budget = Budget(config.budget_seconds)
    controller = tasker = state = guard = None
    acquired = False
    submitted = False
    candidate, reason = Outcome.BLOCKED, "preflight_incomplete"
    framework_status = None
    previous_signal = signal.signal(signal.SIGINT, lambda *_: budget.cancelled.set())
    try:
        lease.acquire()
        acquired = True
        guard = WindowGuard(config.hwnd, config.executable)
        configure_sdk()
        resource = load_resource(config.models, budget)
        controller = Win32Controller(config.hwnd,
                    screencap_method=MaaWin32ScreencapMethodEnum.ScreenDC,
                    mouse_method=MaaWin32InputMethodEnum.Seize,
                    keyboard_method=MaaWin32InputMethodEnum.Seize)
        if not controller.set_screenshot_use_raw_size(True):
            raise RuntimeError("cannot establish raw client screenshot contract")
        wait_job(controller.post_connection(), budget=budget)
        tasker = Tasker()
        state = PilotState(config.uid, budget, journal, guard, max_actions, goal=goal,
                           stir_ms=stir_ms, fruit_clicks=fruit_clicks)
        callbacks = register(resource, state)
        if not callbacks or not tasker.bind(resource, controller) or not tasker.inited:
            raise RuntimeError("Tasker binding or initialization failed")
        if not resource.override_pipeline({"Identity": {"expected": [
                r"^UID[:：]?" + re.escape(config.uid) + "$" ]}}):
            raise RuntimeError("cannot set exact UID precondition")
        guard.check()
        frame = wait_job(controller.post_screencap(), budget=budget).get()
        validate_frame(frame)
        reader = Reader(resource, tasker, budget)
        if not check_identity(reader, frame, config.uid):
            raise RuntimeError("current frame UID is missing or mismatched")
        if not cv2.imwrite(str(journal.root / "preflight.png"), frame):
            raise OSError("could not preserve preflight evidence")
        journal.event("preflight", sdk="5.16.1", target=asdict(guard.original),
                      dimensions=[1920, 1080], input_validated=False,
                      privilege=privilege or {}, resource_sha256=resource_digest())
        if not execute:
            candidate = Outcome.SUCCEEDED
            reason = "read_only_preflight_passed_input_not_validated"
        else:
            state.gate()
            if lease.stop_requested() or guard.f8_pressed():
                budget.cancelled.set()
            budget.check()
            job = tasker.post_task("Entry")
            submitted = True
            journal.event("pipeline_started", maa_task_id=job.job_id)
            while not job.done:
                if lease.stop_requested() or guard.f8_pressed():
                    budget.cancelled.set()
                budget.check()
                guard.check()
                time.sleep(.02)
            framework_status = str(job.status)
            candidate, reason = state.candidate, state.reason
            if state.error:
                candidate, reason = Outcome.FAILED, state.error
            elif not job.succeeded:
                candidate, reason = Outcome.FAILED, "pipeline_failed"
            if lease.stop_requested() or guard.f8_pressed():
                budget.cancelled.set()
    except Interrupted as error:
        reason = str(error)
    except Exception as error:
        candidate = Outcome.FAILED if submitted else Outcome.BLOCKED
        reason = str(error)
    finally:
        released = cleanup(tasker, controller, may_have_input=submitted)
        if released and submitted and not budget.expired:
            try:
                guard.check()
                image = wait_job(controller.post_screencap(), seconds=2).get()
                validate_frame(image)
                if not cv2.imwrite(str(journal.root / "post_stop.png"), image):
                    raise OSError("post-stop frame write failed")
                journal.event("post_stop_frame", input_release_confirmed=True)
            except Exception as error:
                journal.event("post_stop_frame_unavailable", reason=str(error))
        if acquired:
            try:
                if lease.stop_requested():
                    budget.cancelled.set()
                lease.release(released)
            except Exception as error:
                released = False
                reason = f"ownership release failed: {error}"
        if guard is not None and guard.f8_pressed():
            budget.cancelled.set()
        outcome = final_outcome(candidate, cancelled=budget.cancelled.is_set(),
                                expired=budget.expired, released=released)
        result = {"task_id": task_id, "run_id": run_id,
                  "goal": goal if execute else "preflight",
                  "outcome": outcome, "reason": reason, "framework_status": framework_status,
                  "released": released, "execute": execute,
                  "action_count": state.action_count if state else 0,
                  "goal_evidence": state.goal_evidence if state else None,
                  "result_path": str(journal.root / "result.json")}
        try:
            journal.finish(result)
        finally:
            signal.signal(signal.SIGINT, previous_signal)
    return result
