"""Public standalone commands; live input requires an explicit run subcommand."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys
import time

from .config import Config
from .domain import OrderState, decide
from .lifecycle import request_stop
from .models import fetch_models


def write_report(result, report):
    """An elevated child cannot reach the launcher's console, so it commits its result here."""
    if report is None:
        return
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")


def privilege_gate(config, argv, args):
    """Decide whether this process may act; returns (observation, result-or-None).

    A game that requests administrator rights runs at a higher integrity level, so the
    operating system discards this process's synthetic input while the SDK still reports
    success. The gate refuses or relaunches once instead of producing that false success.
    """
    from .windows import (WindowGuard, current_integrity, integrity_name, privilege_required,
                          process_integrity)

    guard = WindowGuard(config.hwnd, config.executable)
    host = current_integrity()
    target = process_integrity(guard.original.pid)
    observation = {"host_integrity": integrity_name(host),
                   "target_integrity": None if target is None else integrity_name(target),
                   "elevation_required": privilege_required(host, target)}
    if not observation["elevation_required"]:
        return observation, None
    if getattr(args, "elevate", False) and not getattr(args, "elevation_retry", False):
        from .elevate import run as relaunch

        return observation, relaunch(argv)
    return observation, {"outcome": "Blocked", "reason": "elevation_required",
                         "input_sent": False, **observation}


def main(argv=None):
    raw = list(sys.argv[1:]) if argv is None else list(argv)
    parser = argparse.ArgumentParser(description="Experimental 1-1 single-delivery MAA pilot")
    sub = parser.add_subparsers(dest="command", required=True)
    models = sub.add_parser("models", help="explicitly download checksum-pinned OCR models")
    models.add_argument("--bundle", type=Path, required=True)
    analyze = sub.add_parser("analyze", help="recognize an image without desktop input")
    analyze.add_argument("image", type=Path)
    analyze.add_argument("--models", type=Path, required=True)
    for name in ("doctor", "run-single-delivery", "run-round-1-1"):
        command = sub.add_parser(name)
        command.add_argument("--config", type=Path, required=True)
        command.add_argument("--elevate", action="store_true",
                             help="relaunch once as administrator when the target outranks this process")
        command.add_argument("--report", type=Path, help=argparse.SUPPRESS)
        command.add_argument("--elevation-retry", action="store_true", help=argparse.SUPPRESS)
        if name == "run-single-delivery":
            command.add_argument("--max-actions", type=int, choices=range(1, 17), default=16,
                                 metavar="1..16", help="use 1 for the first bounded input trial")
        elif name == "run-round-1-1":
            command.add_argument("--max-actions", type=int, choices=range(1, 201), default=120,
                                 metavar="1..200", help="maximum actions for full round")
            command.add_argument("--stir-ms", type=int, default=4200,
                                 help="blender long-press duration in ms (4200 Lv.1, 2600 Lv.2)")
            command.add_argument("--fruit-clicks", type=int, choices=range(1, 4), default=3,
                                 metavar="1..3", help="fruit clicks per parfait (3 Lv.1, 2 Lv.2, 1 Lv.3)")
    sub.add_parser("stop", help="latch cancellation for the current owned run")
    args = parser.parse_args(raw)
    try:
        if args.command == "models":
            fetch_models(args.bundle.resolve())
            result = {"models": "verified", "bundle": str(args.bundle.resolve())}
        elif args.command == "analyze":
            import cv2
            from .native import OfflineSession, observe

            with OfflineSession(args.models.resolve()) as session:
                image = cv2.imread(str(args.image.resolve()))
                observation = observe(session.read, image)
                result = {"inputs_sent": False, "observation": asdict(observation),
                          "proposal_only": asdict(decide(observation, OrderState(), time.monotonic()))}
        elif args.command == "stop":
            from .windows import state_root

            request_stop(state_root())
            result = {"stop": "requested", "release_confirmed": False}
        else:
            from .runtime import run

            config = Config.load(args.config.resolve())
            privilege, blocked = privilege_gate(config, raw, args)
            result = blocked if blocked is not None else run(
                config, execute=args.command != "doctor",
                max_actions=getattr(args, "max_actions", 16), privilege=privilege,
                goal="round_1_1" if args.command == "run-round-1-1" else "single_delivery",
                stir_ms=getattr(args, "stir_ms", 4200),
                fruit_clicks=getattr(args, "fruit_clicks", 3))
    except Exception as error:
        result = {"outcome": "Blocked", "reason": str(error)}
        write_report(result, getattr(args, "report", None))
        print(json.dumps(result, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    write_report(result, getattr(args, "report", None))
    if "outcome" in result and result["outcome"] != "Succeeded":
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
