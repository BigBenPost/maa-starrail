import json
import time

from maa.custom_action import CustomAction

from maa_starrail.lifecycle import wait_job


def node(**patch):
    return {"recognition": "DirectHit", "action": "Custom", "custom_action": "Record",
            "custom_action_param": {}, "pre_delay": 0, "post_delay": 0,
            "rate_limit": 1, "timeout": 30, **patch}


class Record(CustomAction):
    def __init__(self):
        super().__init__()
        self.calls, self.values = [], []

    def run(self, context, argv):
        self.calls.append(argv.node_name)
        parameters = json.loads(argv.custom_action_param)
        if parameters.get("patch"):
            assert context.override_pipeline({"Value": {"attach": {"value": 42}}})
        if parameters.get("read"):
            self.values.append(context.get_node_data("Value")["attach"]["value"])
        return not parameters.get("fail", False)


def record(native):
    callback = Record()
    assert native.resource.register_custom_action("Record", callback)
    return callback


def test_entry_is_recognized_and_never_bypassed(native):
    callback = record(native)
    job = wait_job(native.tasker.post_task("TestEntry", {"TestEntry": node(
        recognition="ColorMatch", lower=[255, 255, 255], upper=[255, 255, 255], count=10)}),
        require_success=False)
    assert job.failed and not callback.calls


def test_next_first_match_and_leaf_end(native):
    callback = record(native)
    wait_job(native.tasker.post_task("TestEntry", {"TestEntry": node(next=["A", "B"]),
                                                  "A": node(), "B": node()}))
    assert callback.calls == ["TestEntry", "A"]


def test_recovery_leaf_can_report_framework_success(native):
    callback = record(native)
    job = wait_job(native.tasker.post_task("TestEntry", {
        "TestEntry": node(custom_action_param={"fail": True}, on_error=["Recovery"]),
        "Recovery": node()}))
    assert job.succeeded and callback.calls == ["TestEntry", "Recovery"]
    assert any(not item.completed for item in job.get().nodes)


def test_next_timeout_recovery_belongs_to_parent(native):
    callback = record(native)
    wait_job(native.tasker.post_task("TestEntry", {
        "TestEntry": node(next=["Never"], on_error=["Parent"]),
        "Never": node(inverse=True, on_error=["Wrong"]), "Parent": node(), "Wrong": node()}))
    assert callback.calls == ["TestEntry", "Parent"]


def test_context_patch_does_not_leak_to_resource_or_next_task(native):
    callback = record(native)
    assert native.resource.override_pipeline({"Value": {"attach": {"value": 0}}})
    wait_job(native.tasker.post_task("TestEntry", {
        "TestEntry": node(custom_action_param={"patch": True}, next=["Read"]),
        "Read": node(custom_action_param={"read": True})}))
    wait_job(native.tasker.post_task("Read", {"Read": node(custom_action_param={"read": True})}))
    assert callback.values == [42, 0]
    assert native.resource.get_node_data("Value")["attach"]["value"] == 0


def test_post_stop_can_leave_an_interrupted_pipeline_succeeded(native):
    callback = record(native)
    job = native.tasker.post_task("TestEntry", {
        "TestEntry": node(next=["Never"], timeout=5000), "Never": node(inverse=True)})
    until = time.monotonic() + 2
    while not callback.calls:
        assert time.monotonic() < until
        time.sleep(.01)
    wait_job(native.tasker.post_stop())
    assert wait_job(job).succeeded
    assert not native.tasker.running


def test_recursive_jsonc_and_provided_frame_recognition(native, tmp_path):
    directory = tmp_path / "pipeline" / "nested"
    directory.mkdir(parents=True)
    (directory / "test.json").write_text('''{
      // This is parsed by the actual SDK, not a substitute JSON parser.
      "Black": {"recognition":"ColorMatch", "lower":[0,0,0], "upper":[0,0,0],
                "count":100},
      "Both": {"recognition":"And", "all_of":["Black", "Black"],},
    }''')
    wait_job(native.resource.post_bundle(str(tmp_path)))
    assert {"Black", "Both"} <= set(native.resource.node_list)
    image = native.controller.image.copy()
    frames = native.controller.frames
    assert native.read("Both", image).hit
    assert native.controller.frames == frames
