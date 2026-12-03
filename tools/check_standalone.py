"""Rebuild and verify a source copy and installed wheel without Workspace or Git."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


def check(models: Path):
    project = Path(__file__).resolve().parents[1]
    environment = os.environ.copy()
    for name in ("PYTHONPATH", "UV_PROJECT_ENVIRONMENT", "VIRTUAL_ENV", "MAA_STARRAIL_TEST_MODELS"):
        environment.pop(name, None)
    with TemporaryDirectory(prefix="maa-starrail-standalone-") as directory:
        root = Path(directory)
        copy = root / "project"
        shutil.copytree(project, copy, ignore=shutil.ignore_patterns(
            ".venv", ".local", "artifacts", "__pycache__", ".ruff_cache", ".pytest_cache", ".git"))
        for name in ("det.onnx", "rec.onnx", "keys.txt"):
            target = copy / ".local/models/model/ocr" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(models / "model/ocr" / name, target)

        def run(arguments):
            subprocess.run(arguments, cwd=root, env=environment, check=True, timeout=120)

        run(["uv", "sync", "--frozen", "--project", str(copy)])
        run(["uv", "run", "--directory", str(copy), "--frozen", "pytest", "-q"])
        dist = root / "dist"
        run(["uv", "build", "--project", str(copy), "--out-dir", str(dist)])
        wheels = list(dist.glob("*.whl"))
        if len(wheels) != 1:
            raise RuntimeError("expected exactly one newly built wheel")
        code = """
from pathlib import Path
import sys
from maa_starrail.models import ASSETS
from maa_starrail.native import OfflineSession
assert (ASSETS / 'resource/pipeline/kitchen.json').is_file()
assert (ASSETS / 'models.json').is_file()
with OfflineSession(Path(sys.argv[1])) as session:
    assert {'Entry', 'Business'} <= set(session.resource.node_list)
print('PASS installed wheel resources and native initialization, no desktop input')
"""
        run(["uv", "run", "--isolated", "--no-project", "--with", str(wheels[0]),
             "python", "-c", code, str(copy / ".local/models")])
    print("PASS standalone frozen source and wheel; temporary files cleaned")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", type=Path, required=True, help="verified local model bundle")
    arguments = parser.parse_args()
    check(arguments.models.resolve())


if __name__ == "__main__":
    main()
