import sys

from maa_starrail.cli import main
from maa_starrail.elevate import elevated_command
from maa_starrail.windows import integrity_name, privilege_required


def test_higher_target_requires_elevation():
    assert privilege_required(0x3000, 0x4000) is True


def test_equal_or_lower_target_does_not():
    assert privilege_required(0x4000, 0x4000) is False
    assert privilege_required(0x4000, 0x3000) is False


def test_unreadable_target_is_not_assumed_safe():
    assert privilege_required(0x4000, None) is True


def test_integrity_name_is_explicit_about_unknown_levels():
    assert integrity_name(0x2000) == "medium"
    assert integrity_name(0x3000) == "high"
    assert integrity_name(0x1234) == "unknown(4660)"


def test_reactivation_command_repeats_the_subcommand_and_blocks_a_loop(tmp_path):
    report = tmp_path / "result.json"
    command = elevated_command(["doctor", "--config", "pilot.json"], report)
    assert command[0] == sys.executable
    assert command[1:3] == ["-m", "maa_starrail.cli"]
    assert command[3:5] == ["doctor", "--config"]
    assert command[-1] == "--elevation-retry"
    assert command[-3:-1] == ["--report", str(report)]


def test_live_commands_expose_one_shot_elevation(capsys):
    for command in ("doctor", "run-single-delivery"):
        try:
            main([command, "--help"])
        except SystemExit as error:
            assert error.code == 0
        text = capsys.readouterr().out
        assert "--elevate" in text
        assert "--report" not in text and "--elevation-retry" not in text
