"""Bounded jobs, latched cancellation, persistent ownership, and atomic evidence."""

import json
import os
from pathlib import Path
import threading
import time
from uuid import uuid4


class Interrupted(RuntimeError):
    pass


class Budget:
    def __init__(self, seconds: float):
        self.deadline = time.monotonic() + seconds
        self.cancelled = threading.Event()

    @property
    def expired(self):
        return time.monotonic() >= self.deadline

    def check(self):
        if self.cancelled.is_set():
            raise Interrupted("user_cancelled")
        if self.expired:
            raise Interrupted("budget_expired")


def wait_job(job, seconds=5, budget: Budget | None = None, require_success=True):
    deadline = time.monotonic() + seconds
    while not job.done:
        if budget:
            budget.check()
        if time.monotonic() >= deadline:
            raise TimeoutError("MAA job did not finish before deadline")
        time.sleep(.01)
    if budget:
        budget.check()
    if require_success and not job.succeeded:
        raise RuntimeError(f"MAA job {job.job_id} failed: {job.status}")
    return job


def atomic_json(path: Path, value):
    temporary = path.with_name(path.name + "." + uuid4().hex + ".tmp")
    try:
        with temporary.open("x", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


class ControlLease:
    """A crash leaves ownership blocked; it never proves input release by PID absence."""

    def __init__(self, root: Path, run_id: str):
        self.root = root
        self.path = root / "control.json"
        self.stop_path = root / "stop.json"
        self.run_id = run_id
        self.held = False

    def acquire(self):
        self.root.mkdir(parents=True, exist_ok=True)
        with self.path.open("x", encoding="utf-8") as stream:
            json.dump({"version": 1, "run_id": self.run_id, "pid": os.getpid()}, stream)
        self.held = True

    def stop_requested(self):
        if not self.stop_path.exists():
            return False
        return json.loads(self.stop_path.read_text(encoding="utf-8"))["run_id"] == self.run_id

    def release(self, confirmed: bool):
        if not self.held:
            return
        if confirmed:
            if self.stop_path.exists():
                if self.stop_requested():
                    self.stop_path.unlink()
            current = json.loads(self.path.read_text(encoding="utf-8"))
            if current["run_id"] != self.run_id:
                raise RuntimeError("control ownership changed")
            self.path.unlink()
            self.held = False
        else:
            atomic_json(self.path, {"version": 1, "run_id": self.run_id,
                                    "pid": os.getpid(), "quarantined": True})


def request_stop(root: Path):
    value = json.loads((root / "control.json").read_text(encoding="utf-8"))
    if value.get("quarantined"):
        raise RuntimeError("quarantined: inspect and confirm release manually")
    atomic_json(root / "stop.json", {"run_id": value["run_id"]})


class Journal:
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=False)
        self.committed = False
        self.mutex = threading.Lock()

    def event(self, kind, **fields):
        with self.mutex, (self.root / "events.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"version": 1, "at": time.time(), "kind": kind,
                                     **fields}, ensure_ascii=False) + "\n")

    def finish(self, result):
        with self.mutex:
            if self.committed:
                raise RuntimeError("terminal result already committed")
            atomic_json(self.root / "result.json", {"version": 1, **result})
            self.committed = True
