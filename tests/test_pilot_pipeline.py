from pathlib import Path
import json
import time
from types import SimpleNamespace

import cv2
import pytest
from maa.custom_recognition import CustomRecognition

from maa_starrail.domain import Box, Observation, Outcome
from maa_starrail.lifecycle import Budget, Journal, wait_job
from maa_starrail.pilot import PilotState, register


def test_real_resource_wrong_uid_recovers_to_needs_agent_without_input(native, tmp_path):
    state = PilotState("000000000", Budget(3), Journal(tmp_path / "run"),
                       SimpleNamespace(check=lambda: None))
    callbacks = register(native.resource, state)
    native.controller.image = cv2.imread(str(Path(__file__).parent / "fixtures/step23.webp"))
    job = wait_job(native.tasker.post_task("Entry", {"Entry": {"timeout": 50}}))
    assert callbacks and job.succeeded
    assert state.candidate == Outcome.NEEDS_AGENT
    assert state.reason == "no_confirmed_transition"
    assert not native.controller.inputs


def test_synthetic_business_contract_runs_native_actions_and_writes_evidence(native, tmp_path):
    """Synthetic facts exercise SDK callback plumbing, not real delivery/score recognition."""
    state = PilotState("000000000", Budget(5), Journal(tmp_path / "run"),
                       SimpleNamespace(check=lambda: None))
    callbacks = register(native.resource, state)
    inputs = []

    class SyntheticKitchen(CustomRecognition):
        def analyze(self, context, argv):
            phase = len(inputs)
            obs = Observation(str(phase), time.monotonic(), "business", 185 if phase == 2 else 30,
                              products=(Box(604, 624, 185, 112),) if phase == 0 else (),
                              parfait_orders=(Box(466, 247, 95, 75),) if phase == 0 else (),
                              tofu_orders=(Box(486, 400, 44, 45),) if phase < 2 else (),
                              tofu_stock=(Box(1325, 659, 51, 48),), making_mode=True)
            state.last_observation, state.last_image = obs, argv.image.copy()
            return self.AnalyzeResult((0, 0, 1920, 1080), {"frame_id": obs.frame_id})

    recognition = SyntheticKitchen()
    assert native.resource.register_custom_recognition("SyntheticKitchen", recognition)
    native.controller.swipe = lambda *args: inputs.append(args) or True
    wait_job(native.tasker.post_task("Business", {
        "Business": {"custom_recognition": "SyntheticKitchen"}}))
    assert callbacks and state.candidate == Outcome.SUCCEEDED and not state.error
    assert len(inputs) == 2 and state.action_count == 2
    events = [json.loads(line) for line in (state.journal.root / "events.jsonl").read_text().splitlines()]
    submitted = [item for item in events if item["kind"] == "action_submitted"]
    assert [item["intent_kind"] for item in submitted] == ["parfait", "tofu"]
    assert [item["frame_id"] for item in submitted] == ["0", "1"]
    assert (state.journal.root / "goal.png").is_file()
    assert state.goal_evidence["frame_id"] == "2"
    assert state.goal_evidence["score_before"] == 30
    assert state.goal_evidence["score_after"] == 185
    assert not native.controller.inputs


def test_real_callback_uid_precondition_prevents_business_input(native, tmp_path):
    state = PilotState("000000000", Budget(3), Journal(tmp_path / "run"),
                       SimpleNamespace(check=lambda: None))
    callbacks = register(native.resource, state)
    native.controller.image = cv2.imread(str(Path(__file__).parent / "fixtures/audit26.webp"))
    # Entry retries a bounded recognition; its recovery must never become a business success.
    job = wait_job(native.tasker.post_task("Entry", {"Entry": {"timeout": 50}}))
    assert callbacks and job.succeeded
    assert state.candidate == Outcome.NEEDS_AGENT
    assert state.last_observation is None
    assert not native.controller.inputs


def test_callback_fault_stays_latched_even_if_known_ui_reappears(native, tmp_path):
    state = PilotState("000000000", Budget(3), Journal(tmp_path / "run"),
                       SimpleNamespace(check=lambda: None))
    state.error = "capture_failed"
    callbacks = register(native.resource, state)
    native.controller.image = cv2.imread(str(Path(__file__).parent / "fixtures/step23.webp"))
    simulated = []
    native.controller.click_key = lambda key: simulated.append(key) or True
    wait_job(native.tasker.post_task("Restock", {"Identity": {"recognition": "DirectHit"}}))
    assert callbacks and not simulated
    assert state.error == "capture_failed"
    assert state.candidate != Outcome.SUCCEEDED


@pytest.mark.parametrize("limit,expected_actions", [(16, 12), (1, 1)])
def test_native_tutorial_actions_advance_only_after_matching_next_frame(
        native, tmp_path, limit, expected_actions):
    state = PilotState("000000000", Budget(8), Journal(tmp_path / "run"),
                       SimpleNamespace(check=lambda: None), max_actions=limit)
    callbacks = register(native.resource, state)
    frames = ["step23", "step24", "step25", "step26", "step27", "step28",
              "step29", "step30", "step32", "step33", "step34", "step35", "audit12"]
    simulated = []

    def load(name):
        native.controller.image = cv2.imread(str(Path(__file__).parent / f"fixtures/{name}.webp"))

    def advance(kind, *parameters):
        simulated.append((kind, parameters))
        load(frames[len(simulated)])
        return True

    native.controller.click_key = lambda key: advance("key", key)
    native.controller.click = lambda x, y: advance("click", x, y)
    native.controller.swipe = lambda x1, y1, x2, y2, duration: advance(
        "swipe", x1, y1, x2, y2, duration)
    load(frames[0])
    # Test-only identity bypass on an input-recording memory controller, never a desktop.
    job = wait_job(native.tasker.post_task("Entry", {
        "Identity": {"recognition": "DirectHit"}, "Slide4": {"timeout": 50}}), seconds=8)
    assert callbacks and job.succeeded
    assert [item[1][0] for item in simulated[:3]] == [82, 69, 82][:expected_actions]
    assert len(simulated) == expected_actions
    if limit > 1:
        assert simulated[5][0] == "swipe"
    else:
        assert state.reason == "action_limit_reached"
    assert state.candidate == Outcome.NEEDS_AGENT
    assert not state.error
    assert not native.controller.inputs
