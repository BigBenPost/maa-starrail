import json
import sys

import pytest

from maa_starrail.cli import main


def test_help_exposes_only_implemented_commands(capsys):
    with pytest.raises(SystemExit) as error:
        main(["--help"])
    assert error.value.code == 0
    help_text = capsys.readouterr().out
    assert "run-single-delivery" in help_text and "run-round-1-1" in help_text and "resume" not in help_text


def test_linux_cannot_initialize_live_input(tmp_path, capsys):
    if sys.platform == "win32":
        pytest.skip("this negative case requires the non-Windows platform")
    from maa_starrail.runtime import run
    with pytest.raises(RuntimeError, match="require Windows"):
        run(None, execute=True)


def test_missing_frame_is_blocked_with_no_success(capsys):
    # A missing model/frame is a failed diagnostic, never a successful no-op.
    assert main(["analyze", "absent.webp", "--models", "absent-models"]) == 2
    assert json.loads(capsys.readouterr().err)["outcome"] == "Blocked"
