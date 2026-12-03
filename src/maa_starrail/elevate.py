"""One elevated relaunch of the same subcommand, then relay its committed result.

StarRail.exe requests requireAdministrator, so the game runs at High integrity and UIPI
silently discards input from a Medium host. This mirrors the ProjectInterface
`permission_required` contract: the host declares that it needs administrator rights and
restarts itself once, instead of letting every action appear to succeed while the game
ignores it. The child owns the lease, the journal and the goal evidence; this module only
starts it, waits, and returns its result.
"""

import ctypes
from ctypes import wintypes as wt
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SEE_MASK_NOCLOSEPROCESS = 0x00000040
SW_HIDE = 0
WAIT_OBJECT_0 = 0
WAIT_TIMEOUT = 0x102
ERROR_CANCELLED = 1223
RETRY_FLAG = "--elevation-retry"
REPORT_FLAG = "--report"
WAIT_SECONDS = 300


class _ShellExecuteInfo(ctypes.Structure):
    _fields_ = [("cbSize", wt.DWORD), ("fMask", ctypes.c_ulong), ("hwnd", wt.HWND),
                ("lpVerb", wt.LPCWSTR), ("lpFile", wt.LPCWSTR), ("lpParameters", wt.LPCWSTR),
                ("lpDirectory", wt.LPCWSTR), ("nShow", ctypes.c_int), ("hInstApp", wt.HINSTANCE),
                ("lpIDList", ctypes.c_void_p), ("lpClass", wt.LPCWSTR), ("hkeyClass", wt.HKEY),
                ("dwHotKey", wt.DWORD), ("hIcon", wt.HANDLE), ("hProcess", wt.HANDLE)]


def elevated_command(argv, report):
    """The child is this same interpreter and package, plus the retry guard and report path."""
    return [sys.executable, "-m", "maa_starrail.cli", *argv,
            REPORT_FLAG, str(report), RETRY_FLAG]


def run(argv):
    if sys.platform != "win32":
        raise RuntimeError("elevation is only available on Windows")
    folder = Path(tempfile.mkdtemp(prefix="maa-starrail-elevate-"))
    report = folder / "result.json"
    try:
        command = elevated_command(argv, report)
        info = _ShellExecuteInfo()
        info.cbSize = ctypes.sizeof(info)
        info.fMask = SEE_MASK_NOCLOSEPROCESS
        info.lpVerb = "runas"
        info.lpFile = str(Path(sys.executable).resolve())
        info.lpParameters = subprocess.list2cmdline(command[1:])
        info.lpDirectory = str(Path.cwd())
        info.nShow = SW_HIDE
        shell = ctypes.WinDLL("shell32", use_last_error=True)
        shell.ShellExecuteExW.argtypes = [ctypes.POINTER(_ShellExecuteInfo)]
        shell.ShellExecuteExW.restype = wt.BOOL
        if not shell.ShellExecuteExW(ctypes.byref(info)):
            code = ctypes.get_last_error()
            reason = "elevation_cancelled" if code == ERROR_CANCELLED else \
                f"elevation_relaunch_failed: Win32 error {code}"
            return {"outcome": "Blocked", "reason": reason, "input_sent": False}
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
        kernel.WaitForSingleObject.restype = wt.DWORD
        kernel.GetExitCodeProcess.argtypes = [wt.HANDLE, ctypes.POINTER(wt.DWORD)]
        kernel.CloseHandle.argtypes = [wt.HANDLE]
        try:
            waited = kernel.WaitForSingleObject(info.hProcess, WAIT_SECONDS * 1000)
            if waited != WAIT_OBJECT_0:
                return {"outcome": "TimedOut", "reason": "elevated_run_did_not_finish",
                        "input_sent": False}
            exit_code = wt.DWORD()
            kernel.GetExitCodeProcess(info.hProcess, ctypes.byref(exit_code))
        finally:
            kernel.CloseHandle(info.hProcess)
        try:
            result = json.loads(report.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            return {"outcome": "Blocked", "input_sent": False,
                    "reason": f"elevated_run_left_no_result: exit={exit_code.value} {error}"}
        result["elevated_child_exit"] = exit_code.value
        return result
    finally:
        shutil.rmtree(folder, ignore_errors=True)
