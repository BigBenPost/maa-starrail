"""Read-only Win32 target checks. No focus stealing or alternate input backend."""

import ctypes
from ctypes import wintypes as wt
from dataclasses import dataclass
import os
from pathlib import Path
import sys

TOKEN_QUERY = 0x0008
TOKEN_INTEGRITY_LEVEL = 25
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
INTEGRITY_NAMES = {0x0000: "untrusted", 0x1000: "low", 0x2000: "medium", 0x3000: "high",
                   0x4000: "system", 0x5000: "protected"}


class _SidAndAttributes(ctypes.Structure):
    _fields_ = [("Sid", ctypes.c_void_p), ("Attributes", wt.DWORD)]


class _TokenMandatoryLabel(ctypes.Structure):
    _fields_ = [("Label", _SidAndAttributes)]


@dataclass(frozen=True)
class Target:
    hwnd: int
    pid: int
    created: int
    executable: str


def state_root():
    if sys.platform != "win32":
        raise RuntimeError("live commands require Windows; use analyze for offline frames")
    return Path(os.environ["LOCALAPPDATA"]) / "maa-starrail" / "control"


class WindowGuard:
    def __init__(self, hwnd: int, executable: Path):
        if sys.platform != "win32":
            raise RuntimeError("Windows target checks unavailable on this platform")
        self.hwnd = hwnd
        self.executable = str(executable.resolve()).casefold()
        self.user = ctypes.WinDLL("user32", use_last_error=True)
        self.kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        signatures = [
            (self.user, "IsWindow", [wt.HWND], wt.BOOL),
            (self.user, "IsWindowVisible", [wt.HWND], wt.BOOL),
            (self.user, "IsIconic", [wt.HWND], wt.BOOL),
            (self.user, "GetForegroundWindow", [], wt.HWND),
            (self.user, "GetClientRect", [wt.HWND, ctypes.POINTER(wt.RECT)], wt.BOOL),
            (self.user, "GetWindowThreadProcessId", [wt.HWND, ctypes.POINTER(wt.DWORD)], wt.DWORD),
            (self.user, "GetAsyncKeyState", [ctypes.c_int], ctypes.c_short),
            (self.user, "SetProcessDpiAwarenessContext", [wt.HANDLE], wt.BOOL),
            (self.user, "GetThreadDpiAwarenessContext", [], wt.HANDLE),
            (self.user, "AreDpiAwarenessContextsEqual", [wt.HANDLE, wt.HANDLE], wt.BOOL),
            (self.user, "OpenInputDesktop", [wt.DWORD, wt.BOOL, wt.DWORD], wt.HANDLE),
            (self.user, "CloseDesktop", [wt.HANDLE], wt.BOOL),
            (self.user, "GetThreadDesktop", [wt.DWORD], wt.HANDLE),
            (self.user, "GetUserObjectInformationW", [wt.HANDLE, ctypes.c_int, wt.LPVOID,
                 wt.DWORD, ctypes.POINTER(wt.DWORD)], wt.BOOL),
            (self.kernel, "GetCurrentThreadId", [], wt.DWORD),
            (self.kernel, "OpenProcess", [wt.DWORD, wt.BOOL, wt.DWORD], wt.HANDLE),
            (self.kernel, "CloseHandle", [wt.HANDLE], wt.BOOL),
            (self.kernel, "QueryFullProcessImageNameW", [wt.HANDLE, wt.DWORD, wt.LPWSTR,
                                                       ctypes.POINTER(wt.DWORD)], wt.BOOL),
            (self.kernel, "GetProcessTimes", [wt.HANDLE] + [ctypes.POINTER(wt.FILETIME)] * 4,
             wt.BOOL),
        ]
        for dll, name, args, result in signatures:
            function = getattr(dll, name)
            function.argtypes = args
            function.restype = result
        # A fresh CLI process owns this choice; calling it twice (e.g. privilege_gate then run)
        # returns FALSE once already set, so accept an already-established PerMonitorV2 context.
        pm_v2 = ctypes.c_void_p(-4)
        if not self.user.SetProcessDpiAwarenessContext(pm_v2):
            current = self.user.GetThreadDpiAwarenessContext()
            if not self.user.AreDpiAwarenessContextsEqual(current, pm_v2):
                raise RuntimeError("cannot establish per-monitor-aware raw pixel coordinates")
        self.original = self.snapshot()

    def snapshot(self):
        desktop = self.user.OpenInputDesktop(0, False, 1)
        if not desktop:
            raise RuntimeError("unavailable interactive input desktop")
        try:
            names = []
            for handle in (desktop, self.user.GetThreadDesktop(self.kernel.GetCurrentThreadId())):
                name = ctypes.create_unicode_buffer(256)
                needed = wt.DWORD()
                if not self.user.GetUserObjectInformationW(handle, 2, name, ctypes.sizeof(name),
                                                          ctypes.byref(needed)):
                    raise ctypes.WinError(ctypes.get_last_error())
                names.append(name.value)
            if names[0] != names[1] or names[0].casefold() != "default":
                raise RuntimeError("input desktop is locked, secure, or different from this process")
        finally:
            self.user.CloseDesktop(desktop)
        if not self.user.IsWindow(self.hwnd) or not self.user.IsWindowVisible(self.hwnd):
            raise RuntimeError("target window missing or not visible")
        if self.user.IsIconic(self.hwnd) or self.user.GetForegroundWindow() != self.hwnd:
            raise RuntimeError("target must remain foreground and unminimized")
        rect = wt.RECT()
        if not self.user.GetClientRect(self.hwnd, ctypes.byref(rect)):
            raise ctypes.WinError(ctypes.get_last_error())
        if (rect.right - rect.left, rect.bottom - rect.top) != (1920, 1080):
            raise RuntimeError("target client must be exactly 1920x1080 raw pixels")
        pid = wt.DWORD()
        if not self.user.GetWindowThreadProcessId(self.hwnd, ctypes.byref(pid)):
            raise ctypes.WinError(ctypes.get_last_error())
        process = self.kernel.OpenProcess(0x1000, False, pid.value)
        if not process:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            size = wt.DWORD(32768)
            buffer = ctypes.create_unicode_buffer(size.value)
            if not self.kernel.QueryFullProcessImageNameW(process, 0, buffer, ctypes.byref(size)):
                raise ctypes.WinError(ctypes.get_last_error())
            actual = str(Path(buffer.value).resolve()).casefold()
            if actual != self.executable or Path(actual).name != "starrail.exe":
                raise RuntimeError("target process does not match explicit StarRail.exe path")
            times = [wt.FILETIME() for _ in range(4)]
            if not self.kernel.GetProcessTimes(process, *(ctypes.byref(t) for t in times)):
                raise ctypes.WinError(ctypes.get_last_error())
            created = times[0].dwLowDateTime | times[0].dwHighDateTime << 32
            return Target(self.hwnd, pid.value, created, actual)
        finally:
            self.kernel.CloseHandle(process)

    def check(self):
        if self.snapshot() != self.original:
            raise RuntimeError("target identity changed")

    def f8_pressed(self):
        return bool(self.user.GetAsyncKeyState(0x77) & 0x8000)


def integrity_name(value):
    return INTEGRITY_NAMES.get(value, f"unknown({value})")


def _integrity_api():
    advapi = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wt.HANDLE
    kernel.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
    kernel.OpenProcess.restype = wt.HANDLE
    kernel.CloseHandle.argtypes = [wt.HANDLE]
    advapi.OpenProcessToken.argtypes = [wt.HANDLE, wt.DWORD, ctypes.POINTER(wt.HANDLE)]
    advapi.GetTokenInformation.argtypes = [wt.HANDLE, ctypes.c_int, ctypes.c_void_p,
                                           wt.DWORD, ctypes.POINTER(wt.DWORD)]
    advapi.GetSidSubAuthorityCount.argtypes = [ctypes.c_void_p]
    advapi.GetSidSubAuthorityCount.restype = ctypes.POINTER(ctypes.c_ubyte)
    advapi.GetSidSubAuthority.argtypes = [ctypes.c_void_p, wt.DWORD]
    advapi.GetSidSubAuthority.restype = ctypes.POINTER(wt.DWORD)
    return advapi, kernel


def _token_integrity(advapi, token):
    # The mandatory label is a SID whose last sub-authority carries the level.
    buffer = ctypes.create_string_buffer(256)
    size = wt.DWORD()
    if not advapi.GetTokenInformation(token, TOKEN_INTEGRITY_LEVEL, buffer,
                                      ctypes.sizeof(buffer), ctypes.byref(size)):
        raise ctypes.WinError(ctypes.get_last_error())
    label = _TokenMandatoryLabel.from_buffer(buffer)
    count = advapi.GetSidSubAuthorityCount(label.Label.Sid)[0]
    if count < 1:
        raise RuntimeError("integrity SID carries no sub-authority")
    return advapi.GetSidSubAuthority(label.Label.Sid, count - 1)[0]


def current_integrity():
    if sys.platform != "win32":
        raise RuntimeError("live commands require Windows; use analyze for offline frames")
    advapi, kernel = _integrity_api()
    token = wt.HANDLE()
    if not advapi.OpenProcessToken(kernel.GetCurrentProcess(), TOKEN_QUERY, ctypes.byref(token)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return _token_integrity(advapi, token)
    finally:
        kernel.CloseHandle(token)


def process_integrity(pid):
    """Return the target's level, or None when it cannot be read; absent is not a level."""
    if sys.platform != "win32":
        return None
    advapi, kernel = _integrity_api()
    process = kernel.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not process:
        return None
    token = wt.HANDLE()
    try:
        if not advapi.OpenProcessToken(process, TOKEN_QUERY, ctypes.byref(token)):
            return None
        return _token_integrity(advapi, token)
    finally:
        if token:
            kernel.CloseHandle(token)
        kernel.CloseHandle(process)


def privilege_required(host, target):
    """UIPI discards input from a lower integrity process without reporting a failure."""
    return target is None or target > host

