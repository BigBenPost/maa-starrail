import json
from types import SimpleNamespace

import pytest

from maa_starrail.config import Config
from maa_starrail.lifecycle import Budget, ControlLease, Interrupted, Journal, request_stop
from maa_starrail.runtime import cleanup


def test_exclusive_lease_and_quarantine_survive_a_new_process_attempt(tmp_path):
    owner = ControlLease(tmp_path, "one")
    owner.acquire()
    with pytest.raises(FileExistsError):
        ControlLease(tmp_path, "two").acquire()
    request_stop(tmp_path)
    assert owner.stop_requested()
    owner.release(False)
    assert json.loads(owner.path.read_text())["quarantined"]
    with pytest.raises(FileExistsError):
        ControlLease(tmp_path, "three").acquire()
    with pytest.raises(RuntimeError, match="quarantined"):
        request_stop(tmp_path)


def test_confirmed_release_and_stale_stop_do_not_cancel_next_run(tmp_path):
    first = ControlLease(tmp_path, "one")
    first.acquire()
    request_stop(tmp_path)
    first.release(True)
    second = ControlLease(tmp_path, "two")
    second.acquire()
    assert not second.stop_requested()
    second.release(True)


def test_result_once_and_runs_never_overwrite(tmp_path):
    journal = Journal(tmp_path / "run")
    journal.finish({"outcome": "NeedsAgent"})
    with pytest.raises(RuntimeError):
        journal.finish({"outcome": "Succeeded"})
    with pytest.raises(FileExistsError):
        Journal(tmp_path / "run")
    assert json.loads((journal.root / "result.json").read_text())["outcome"] == "NeedsAgent"


def test_cancel_latches_and_expired_budget_does_not_extend():
    budget = Budget(5)
    budget.cancelled.set()
    for _ in range(2):
        with pytest.raises(Interrupted, match="user_cancelled"):
            budget.check()
    expired = Budget(-1)
    with pytest.raises(Interrupted, match="budget_expired"):
        expired.check()


def test_read_only_cleanup_never_posts_input():
    class RejectAll:
        def __getattr__(self, name):
            raise AssertionError(f"read-only preflight attempted {name}")

    assert cleanup(None, RejectAll(), may_have_input=False)


def test_failed_stop_does_not_post_releases_behind_uncertain_queue():
    class Controller:
        def post_key_up(self, **_):
            pytest.fail("must not queue release before tasker stopped")

    failed = SimpleNamespace(done=True, succeeded=False, job_id=1, status="Failed")
    tasker = SimpleNamespace(post_stop=lambda: failed, running=True)
    assert not cleanup(tasker, Controller(), may_have_input=True)


@pytest.mark.parametrize("text", ['{"uid":"000000000","uid":"111111111"}', '{}',
                                  '{"unknown":true}'])
def test_invalid_config_does_not_default_to_a_different_account(tmp_path, text):
    path = tmp_path / "config.json"
    path.write_text(text)
    with pytest.raises(ValueError):
        Config.load(path)


def valid_config():
    return {"uid": "000000000", "hwnd": 123, "executable": "StarRail.exe",
            "models": "models", "artifacts": "artifacts", "isolated_desktop": True,
            "budget_seconds": 90, "mode": "standalone"}


@pytest.mark.parametrize("patch", [{"mode": "workspace"}, {"budget_seconds": True},
                                    {"hwnd": True}, {"uid": 123456789},
                                    {"isolated_desktop": "true"}, {"extra": "ignored?"}])
def test_strict_config_rejects_typos_and_integration_downgrade(tmp_path, patch):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({**valid_config(), **patch}))
    with pytest.raises(ValueError):
        Config.load(path)


def test_config_paths_are_relative_to_file_not_cwd(tmp_path, monkeypatch):
    path = tmp_path / "config.json"
    path.write_text(json.dumps(valid_config()))
    monkeypatch.chdir(tmp_path.parent)
    assert Config.load(path).models == tmp_path / "models"
