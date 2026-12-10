#!/usr/bin/env python3
"""
SlashFocus Guard + Local Dashboard Server + Native Win32 System Tray (pure ctypes, ~20 MB RAM)
- Serves Live Cockpit Dashboard + REST API on http://127.0.0.1:7742 (configurable via config.json)
- Enforces custom editable Process rules dynamically on Windows (LOCKED / POMODORO / SLEEP / ALWAYS)
- Syncs live Focus Block + domain blocklist to the Chromium MV3 extension via GET /api/ext-rules
- Fires native Windows Toast notifications on block + sleep cutoff warnings
- Runs cleanly headless on macOS / Linux (HTTP dashboard + browser extension sync)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR))
import slashfocus_core  # noqa: E402

HOME_DIR = slashfocus_core.HOME_DIR
DASHBOARD_HTML = APP_DIR / "dashboard.html"
STATIC_DIR = APP_DIR / "static"
MANIFEST_FILE = APP_DIR / "manifest.webmanifest"
SW_FILE = APP_DIR / "sw.js"
ICON_192 = APP_DIR / "icon-192.png"
ICON_512 = APP_DIR / "icon-512.png"
ICON_PATH = APP_DIR / "foco_tray.ico"
PID_FILE = HOME_DIR / "slashfocus_guard.pid"
LOG_FILE = HOME_DIR / "slashfocus_guard.log"


def _host_port() -> tuple[str, int]:
    cfg = slashfocus_core.get_config()
    return str(cfg.get("host") or "127.0.0.1"), int(cfg.get("port") or 7742)


def _log(msg: str) -> None:
    try:
        HOME_DIR.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with LOG_FILE.open("a", encoding="utf-8") as fh:
            fh.write(f"[{ts}] {msg}\n")
    except Exception:
        pass


def ensure_tray_icon() -> Path:
    if ICON_PATH.exists() and ICON_PATH.stat().st_size > 200:
        return ICON_PATH
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (64, 64), (11, 12, 12, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, 59, 59], radius=12, fill=(11, 12, 12, 255), outline=(230, 194, 96, 255), width=5)
    d.ellipse([21, 21, 43, 43], fill=(230, 194, 96, 255))
    img.save(ICON_PATH, format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    return ICON_PATH


def run_tray_loop(srv: ThreadingHTTPServer, host: str, port: int) -> None:
    """Pure stdlib ctypes Win32 System Tray (zero pywin32 dependency)."""
    if sys.platform != "win32":
        raise RuntimeError("Win32 tray is Windows-only")

    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    shell32 = ctypes.windll.shell32
    kernel32 = ctypes.windll.kernel32

    LRESULT = ctypes.c_ssize_t
    WNDPROCTYPE = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

    WM_NULL = 0x0000
    WM_DESTROY = 0x0002
    WM_COMMAND = 0x0111
    WM_USER = 0x0400
    WM_LBUTTONUP = 0x0202
    WM_LBUTTONDBLCLK = 0x0203
    WM_RBUTTONUP = 0x0205
    WM_TRAY = WM_USER + 20

    IMAGE_ICON = 1
    LR_LOADFROMFILE = 0x0010
    LR_DEFAULTSIZE = 0x0040
    IDI_APPLICATION = 32512

    NIM_ADD = 0x00000000
    NIM_MODIFY = 0x00000001
    NIM_DELETE = 0x00000002
    NIF_MESSAGE = 0x00000001
    NIF_ICON = 0x00000002
    NIF_TIP = 0x00000004

    MF_STRING = 0x00000000
    MF_SEPARATOR = 0x00000800
    TPM_LEFTALIGN = 0x0000
    TPM_RIGHTBUTTON = 0x0002

    CMD_OPEN = 1001
    CMD_POMO_25 = 1002
    CMD_POMO_50 = 1003
    CMD_POMO_STOP = 1004
    CMD_STATUS = 1005
    CMD_EXIT = 1006

    class WNDCLASSW(ctypes.Structure):
        _fields_ = [
            ("style", wintypes.UINT),
            ("lpfnWndProc", WNDPROCTYPE),
            ("cbClsExtra", ctypes.c_int),
            ("cbWndExtra", ctypes.c_int),
            ("hInstance", wintypes.HINSTANCE),
            ("hIcon", wintypes.HICON),
            ("hCursor", wintypes.HICON),
            ("hbrBackground", wintypes.HBRUSH),
            ("lpszMenuName", wintypes.LPCWSTR),
            ("lpszClassName", wintypes.LPCWSTR),
        ]

    class NOTIFYICONDATAW(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.DWORD),
            ("hWnd", wintypes.HWND),
            ("uID", wintypes.UINT),
            ("uFlags", wintypes.UINT),
            ("uCallbackMessage", wintypes.UINT),
            ("hIcon", wintypes.HICON),
            ("szTip", wintypes.WCHAR * 128),
            ("dwState", wintypes.DWORD),
            ("dwStateMask", wintypes.DWORD),
            ("szInfo", wintypes.WCHAR * 256),
            ("uVersion", wintypes.UINT),
            ("szInfoTitle", wintypes.WCHAR * 64),
            ("dwInfoFlags", wintypes.DWORD),
            ("guidItem", ctypes.c_byte * 16),
            ("hBalloonIcon", wintypes.HICON),
        ]

    user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.DefWindowProcW.restype = LRESULT
    user32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASSW)]
    user32.RegisterClassW.restype = wintypes.ATOM
    user32.CreateWindowExW.argtypes = [
        wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID,
    ]
    user32.CreateWindowExW.restype = wintypes.HWND
    user32.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR, wintypes.UINT, ctypes.c_int, ctypes.c_int, wintypes.UINT]
    user32.LoadImageW.restype = wintypes.HANDLE
    user32.LoadIconW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR]
    user32.LoadIconW.restype = wintypes.HICON
    user32.CreatePopupMenu.restype = wintypes.HMENU
    user32.AppendMenuW.argtypes = [wintypes.HMENU, wintypes.UINT, wintypes.UINT, wintypes.LPCWSTR]
    user32.TrackPopupMenu.argtypes = [
        wintypes.HMENU, wintypes.UINT, ctypes.c_int, ctypes.c_int,
        ctypes.c_int, wintypes.HWND, wintypes.LPVOID,
    ]
    user32.DestroyMenu.argtypes = [wintypes.HMENU]
    user32.RegisterWindowMessageW.argtypes = [wintypes.LPCWSTR]
    user32.RegisterWindowMessageW.restype = wintypes.UINT
    shell32.Shell_NotifyIconW.argtypes = [wintypes.DWORD, ctypes.POINTER(NOTIFYICONDATAW)]
    shell32.Shell_NotifyIconW.restype = wintypes.BOOL
    kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetModuleHandleW.restype = wintypes.HMODULE

    hicon = None
    try:
        ico_path = ensure_tray_icon()
        hicon = user32.LoadImageW(None, str(ico_path), IMAGE_ICON, 0, 0, LR_LOADFROMFILE | LR_DEFAULTSIZE)
    except Exception as e:
        _log(f"Icon load fallback: {e}")
    if not hicon:
        hicon = user32.LoadIconW(None, ctypes.cast(IDI_APPLICATION, wintypes.LPCWSTR))

    WM_TASKBARCREATED = user32.RegisterWindowMessageW("TaskbarCreated")

    def _tooltip() -> str:
        try:
            st = slashfocus_core.get_status(include_telemetry=False)
            pomo = st.get("active_pomodoro")
            p_txt = f" · Focus {pomo['remaining_sec']//60}m" if pomo else ""
            return f"SlashFocus · {st['mode']} ({st['done_count']}/3){p_txt} · Streak {st['stats']['streak']}d"[:127]
        except Exception:
            return "SlashFocus · Zero-Credit Cockpit"

    def _make_nid(hwnd_val: int, flags: int, tip: str = "") -> NOTIFYICONDATAW:
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = hwnd_val
        nid.uID = 1
        nid.uFlags = flags
        nid.uCallbackMessage = WM_TRAY
        nid.hIcon = hicon
        nid.szTip = tip[:127]
        return nid

    def _add_tray_icon(hwnd_val: int) -> bool:
        nid = _make_nid(hwnd_val, NIF_ICON | NIF_MESSAGE | NIF_TIP, _tooltip())
        ok = bool(shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(nid)))
        _log(f"Shell_NotifyIconW(NIM_ADD) hwnd={hwnd_val} ok={ok}")
        return ok

    def _wnd_proc(hwnd_val, msg, wparam, lparam):
        if msg == WM_TASKBARCREATED:
            _add_tray_icon(hwnd_val)
            return 0
        if msg == WM_TRAY:
            ev = lparam & 0xFFFF
            if ev in (WM_LBUTTONUP, WM_LBUTTONDBLCLK):
                webbrowser.open(f"http://{host}:{port}/")
            elif ev == WM_RBUTTONUP:
                st = slashfocus_core.get_status(include_telemetry=False)
                pomo = st.get("active_pomodoro")
                menu = user32.CreatePopupMenu()
                user32.AppendMenuW(menu, MF_STRING, CMD_OPEN, "Open SlashFocus Cockpit")
                user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
                user32.AppendMenuW(menu, MF_STRING, CMD_POMO_25, "Start 25m Focus Sprint")
                user32.AppendMenuW(menu, MF_STRING, CMD_POMO_50, "Start 50m Deep Work Block")
                if pomo:
                    user32.AppendMenuW(menu, MF_STRING, CMD_POMO_STOP, f"Stop Focus Block ({pomo['remaining_sec']//60}m left)")
                user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
                user32.AppendMenuW(menu, MF_STRING, CMD_STATUS, "Show Status (Toast)")
                user32.AppendMenuW(menu, MF_STRING, CMD_EXIT, "Quit SlashFocus")
                pt = wintypes.POINT()
                user32.GetCursorPos(ctypes.byref(pt))
                user32.SetForegroundWindow(hwnd_val)
                user32.TrackPopupMenu(menu, TPM_LEFTALIGN | TPM_RIGHTBUTTON, pt.x, pt.y, 0, hwnd_val, None)
                user32.PostMessageW(hwnd_val, WM_NULL, 0, 0)
                user32.DestroyMenu(menu)
            return 0
        if msg == WM_COMMAND:
            cmd = wparam & 0xFFFF
            if cmd == CMD_OPEN:
                webbrowser.open(f"http://{host}:{port}/")
            elif cmd == CMD_POMO_25:
                slashfocus_core.start_pomodoro("25m Sprint (Tray)", 25, mode="timer", shield=True)
                send_toast("SlashFocus · 25m Sprint ACTIVE", "Focus domains locked in your browser shield. Stay locked in.")
            elif cmd == CMD_POMO_50:
                slashfocus_core.start_pomodoro("50m Deep Work (Tray)", 50, mode="timer", shield=True)
                send_toast("SlashFocus · 50m Deep Work ACTIVE", "Craft block running. Distracting feeds locked until completion.")
            elif cmd == CMD_POMO_STOP:
                slashfocus_core.stop_pomodoro(completed=False)
                send_toast("SlashFocus · Focus Stopped", "Timer stopped and Focus-only locks released.")
            elif cmd == CMD_STATUS:
                st = slashfocus_core.get_status(include_telemetry=False)
                send_toast(
                    f"SlashFocus · {st['mode']} ({st['done_count']}/3)",
                    f"Missing: {', '.join(st['missing']) or 'NONE'} | Streak: {st['stats']['streak']}d | Shorts blocked: {st['total_shorts_blocked']}",
                )
            elif cmd == CMD_EXIT:
                nid = _make_nid(hwnd_val, 0)
                shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(nid))
                user32.DestroyWindow(hwnd_val)
                threading.Thread(target=srv.shutdown, daemon=True).start()
            return 0
        if msg == WM_DESTROY:
            user32.PostQuitMessage(0)
            return 0
        return user32.DefWindowProcW(hwnd_val, msg, wparam, lparam)

    wnd_proc_cb = WNDPROCTYPE(_wnd_proc)
    hinst = kernel32.GetModuleHandleW(None)
    class_name = "SlashFocusTrayWindow"

    wc = WNDCLASSW()
    wc.lpfnWndProc = wnd_proc_cb
    wc.hInstance = hinst
    wc.lpszClassName = class_name
    user32.RegisterClassW(ctypes.byref(wc))

    hwnd = user32.CreateWindowExW(
        0, class_name, "SlashFocusTray", 0, 0, 0, 0, 0, None, None, hinst, None
    )
    if not hwnd:
        raise RuntimeError(f"CreateWindowExW failed: err={kernel32.GetLastError()}")

    _add_tray_icon(hwnd)

    def _tip_updater():
        while True:
            time.sleep(15)
            try:
                nid = _make_nid(hwnd, NIF_TIP, _tooltip())
                if not shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(nid)):
                    _add_tray_icon(hwnd)
            except Exception:
                break

    threading.Thread(target=_tip_updater, daemon=True).start()

    msg = wintypes.MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
        user32.TranslateMessage(ctypes.byref(msg))
        user32.DispatchMessageW(ctypes.byref(msg))


def send_toast(title: str, body: str) -> None:
    if sys.platform != "win32":
        return
    safe_t = title.replace("'", "").replace("<", "").replace(">", "").replace("&", "and")
    safe_b = body.replace("'", "").replace("<", "").replace(">", "").replace("&", "and")
    ps = f"""
    [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
    [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
    $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
    $xml.LoadXml('<toast><visual><binding template="ToastText02"><text id="1">{safe_t}</text><text id="2">{safe_b}</text></binding></visual></toast>')
    $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
    [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("SlashFocus.Guard").Show($toast)
    """
    try:
        subprocess.Popen(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
            creationflags=0x08000000,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass


def running_blocked_procs(proc_patterns: list[str]) -> list[str]:
    if not proc_patterns or sys.platform != "win32":
        return []
    found = []
    try:
        out = subprocess.check_output(
            ["tasklist", "/FO", "CSV", "/NH"],
            creationflags=0x08000000,
            text=True,
            errors="ignore",
            timeout=5,
        ).lower()
        for proc in proc_patterns:
            p = proc.strip().lower()
            if p and f'"{p}"' in out:
                found.append(p)
    except Exception:
        pass
    return found


def kill_proc(proc: str) -> None:
    if sys.platform != "win32":
        return
    try:
        subprocess.run(
            ["taskkill", "/F", "/IM", proc],
            creationflags=0x08000000,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
    except Exception:
        pass


def guard_loop() -> None:
    last_block_toast = 0.0
    sleep_notified_day: set[str] = set()
    was_pomo_active = False
    host, port = _host_port()
    while True:
        try:
            st = slashfocus_core.get_status(include_telemetry=False)
            now = datetime.now()
            (sh, sm), (eh, em) = slashfocus_core.get_sleep_window_hm()
            warn_total = (sh * 60 + sm - 5) % (24 * 60)
            wh, wm = divmod(warn_total, 60)
            sleep_lbl = f"{sh:02d}:{sm:02d}"
            sleep_range = f"{sh:02d}:{sm:02d}-{eh:02d}:{em:02d}"

            day_tag_warn = f"{st['today']}_warn"
            day_tag_cut = f"{st['today']}_cut"

            pomo_now = bool(st.get("active_pomodoro"))
            if was_pomo_active and not pomo_now:
                send_toast("FOCUS BLOCK COMPLETE!", "Session logged. Focus-only domain locks released.")
            was_pomo_active = pomo_now

            if (now.hour, now.minute) == (wh, wm) and day_tag_warn not in sleep_notified_day:
                sleep_notified_day.add(day_tag_warn)
                send_toast(f"SlashFocus — 5 Minutes Left", f"Screen cutoff at {sleep_lbl}. Save your work and close tabs.")
            elif (now.hour, now.minute) == (sh, sm) and day_tag_cut not in sleep_notified_day:
                sleep_notified_day.add(day_tag_cut)
                send_toast(f"{sleep_lbl} CUTOFF — SLEEP LOCK", "Close screens and feeds now. Real sleep fixes tomorrow.")

            active_procs = st.get("active_procs") or []
            if active_procs:
                procs = running_blocked_procs(active_procs)
                if procs:
                    now_ts = time.time()
                    for p in procs:
                        kill_proc(p)
                        slashfocus_core.log_rule_hit(p)
                    if now_ts - last_block_toast > 25:
                        last_block_toast = now_ts
                        if st["mode"] == "SLEEP_LOCK":
                            send_toast(f"SLEEP LOCK ACTIVE ({sleep_range})", f"Blocked: {', '.join(procs)}. Time to rest.")
                        else:
                            send_toast(
                                f"SlashFocus BLOCKED: {', '.join(procs)}",
                                f"Missing: {', '.join(st['missing']) or 'Focus block active'}. Open http://{host}:{port}",
                            )
        except Exception:
            pass
        time.sleep(6)


class SlashFocusHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, obj: dict, code: int = 200) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urllib.parse.urlsplit(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)
        if path in ("/", "/index.html"):
            html = DASHBOARD_HTML.read_bytes()
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return
        static_map = {
            "/manifest.webmanifest": (MANIFEST_FILE, "application/manifest+json; charset=utf-8"),
            "/sw.js": (SW_FILE, "application/javascript; charset=utf-8"),
            "/icon-192.png": (ICON_192, "image/png"),
            "/icon-512.png": (ICON_512, "image/png"),
        }
        if path in static_map:
            fpath, ctype = static_map[path]
            if fpath.exists():
                raw = fpath.read_bytes()
                self.send_response(200)
                self._cors()
                self.send_header("Content-Type", ctype)
                if path == "/sw.js":
                    self.send_header("Service-Worker-Allowed", "/")
                    self.send_header("Cache-Control", "no-cache")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
        if path.startswith("/static/"):
            rel = path[len("/static/"):].lstrip("/")
            fpath = (STATIC_DIR / rel).resolve()
            if str(fpath).startswith(str(STATIC_DIR.resolve())) and fpath.is_file():
                ext = fpath.suffix.lower()
                ctype = {
                    ".css": "text/css; charset=utf-8",
                    ".js": "application/javascript; charset=utf-8",
                    ".svg": "image/svg+xml",
                    ".png": "image/png",
                    ".jpg": "image/jpeg",
                    ".jpeg": "image/jpeg",
                    ".webp": "image/webp",
                }.get(ext, "application/octet-stream")
                raw = fpath.read_bytes()
                self.send_response(200)
                self._cors()
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
        if path == "/api/state":
            self._send_json(slashfocus_core.get_status(include_telemetry=True))
            return
        if path == "/api/ext-rules":
            self._send_json(slashfocus_core.get_ext_rules())
            return
        if path == "/api/shorts-hit":
            self._send_json(slashfocus_core.log_shorts_hit())
            return
        if path == "/api/rule-hit":
            pat = (qs.get("pattern") or [""])[0]
            self._send_json(slashfocus_core.log_rule_hit(pat))
            return
        if path == "/api/detox/audio":
            fpath = slashfocus_core.get_reset_audio_path()
            if not fpath or not fpath.is_file():
                self._send_json({"error": "No guided reset audio configured in config.json."}, 404)
                return
            size = fpath.stat().st_size
            ctype = "audio/mpeg" if fpath.suffix.lower() == ".mp3" else "audio/mp4"
            rng = self.headers.get("Range")
            if rng and rng.startswith("bytes="):
                spec = rng.split("=", 1)[1].split(",")[0].strip()
                s_str, _, e_str = spec.partition("-")
                start = int(s_str) if s_str else 0
                end = int(e_str) if e_str else size - 1
                start = max(0, min(start, size - 1))
                end = max(start, min(end, size - 1))
                chunk_len = end - start + 1
                with fpath.open("rb") as fh:
                    fh.seek(start)
                    data = fh.read(chunk_len)
                self.send_response(206)
                self._cors()
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            raw = fpath.read_bytes()
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        if path == "/api/day":
            date_s = (qs.get("date") or [slashfocus_core.today_key()])[0]
            try:
                self._send_json(slashfocus_core.get_day_detail(date_s))
            except ValueError as ve:
                self._send_json({"error": str(ve)}, 400)
            return
        self._send_json({"error": "not found"}, 404)

    def do_POST(self) -> None:
        path = urllib.parse.urlsplit(self.path).path
        length = int(self.headers.get("Content-Length", "0") or "0")
        body = {}
        if length > 0:
            try:
                body = json.loads(self.rfile.read(length).decode("utf-8"))
            except Exception:
                body = {}
        try:
            if path == "/api/complete":
                st = slashfocus_core.complete_proof(
                    body.get("key", ""),
                    body.get("note", ""),
                    photo=body.get("photo", ""),
                    minutes=int(body.get("minutes", 0) or 0),
                )
                if st["done_count"] == 3 and st["unlocked"]:
                    send_toast("3/3 PROOFS COMPLETE!", "Blocked apps unlocked for today with zero guilt. Well earned.")
                self._send_json(st)
                return
            if path == "/api/pomodoro":
                st = slashfocus_core.log_pomodoro(body.get("task", "Focus"), int(body.get("minutes", 10)))
                self._send_json(st)
                return
            if path == "/api/pomo/start":
                st = slashfocus_core.start_pomodoro(
                    body.get("task", "Open Flow"),
                    int(body.get("minutes", 25) or 25),
                    task_id=body.get("task_id"),
                    done_when=body.get("done_when", ""),
                    mode=body.get("mode", "flow"),
                    shield=body.get("shield"),
                )
                self._send_json(st)
                return
            if path == "/api/pomo/to-flow":
                self._send_json(slashfocus_core.convert_to_flow())
                return
            if path == "/api/studio/prefs":
                st = slashfocus_core.update_studio_prefs(
                    sacred_name=body.get("sacred_name"),
                    sacred_url=body.get("sacred_url"),
                    backdrop=body.get("backdrop"),
                    fx=body.get("fx"),
                    shield=body.get("shield"),
                )
                self._send_json(st)
                return
            if path == "/api/studio/shield":
                self._send_json(slashfocus_core.toggle_active_shield(bool(body.get("enabled", False))))
                return
            if path == "/api/pomo/stop":
                self._send_json(slashfocus_core.stop_pomodoro(completed=bool(body.get("completed", False))))
                return
            if path == "/api/shorts-hit":
                self._send_json(slashfocus_core.log_shorts_hit())
                return
            if path == "/api/rule-hit":
                self._send_json(slashfocus_core.log_rule_hit(body.get("pattern", "")))
                return
            if path == "/api/rules/add":
                st = slashfocus_core.add_rule(
                    body.get("kind", "domain"),
                    body.get("pattern", ""),
                    body.get("mode", "POMO_SLEEP"),
                    body.get("label", ""),
                )
                self._send_json(st)
                return
            if path == "/api/rules/enable":
                self._send_json(slashfocus_core.enable_rule(body.get("id", "")))
                return
            if path == "/api/rules/unlock-request":
                self._send_json(slashfocus_core.request_rule_unlock(body.get("id", ""), body.get("action", "remove")))
                return
            if path == "/api/rules/unlock-confirm":
                self._send_json(slashfocus_core.confirm_rule_unlock(body.get("id", "")))
                return
            if path == "/api/todo/done":
                self._send_json(slashfocus_core.complete_todo_mission(int(body.get("id", 0))))
                return
            if path == "/api/todo/add":
                st = slashfocus_core.add_todo_task(
                    body.get("title", ""),
                    body.get("category", "General"),
                    body.get("priority", "Medium"),
                    int(body.get("minutes", 25) or 25),
                    body.get("done_when", ""),
                )
                self._send_json(st)
                return
            if path == "/api/todo/toggle":
                self._send_json(slashfocus_core.toggle_todo_task(int(body.get("id", 0))))
                return
            if path == "/api/todo/delete":
                self._send_json(slashfocus_core.delete_todo_task(int(body.get("id", 0))))
                return
            if path == "/api/journal/add":
                st = slashfocus_core.add_journal_entry(
                    body.get("text", ""),
                    body.get("mood", "clear"),
                    body.get("tag", "note"),
                )
                self._send_json(st)
                return
            if path == "/api/trackers/add":
                st = slashfocus_core.add_tracker(
                    body.get("horizon", "daily"),
                    body.get("title", ""),
                    int(body.get("target", 1) or 1),
                    body.get("unit", ""),
                    body.get("auto_metric", "manual"),
                )
                self._send_json(st)
                return
            if path == "/api/trackers/step":
                self._send_json(slashfocus_core.step_tracker(body.get("id", ""), int(body.get("delta", 1) or 1)))
                return
            if path == "/api/trackers/remove":
                self._send_json(slashfocus_core.remove_tracker(body.get("id", "")))
                return
            if path == "/api/routine/toggle":
                val = body.get("value")
                st = slashfocus_core.toggle_routine_item(
                    body.get("id", ""),
                    value=int(val) if val is not None else None,
                    done=body.get("done"),
                )
                self._send_json(st)
                return
            if path == "/api/routine/add":
                st = slashfocus_core.add_routine_item(
                    body.get("group", "care"),
                    body.get("sub", "Afternoon & World"),
                    body.get("title", ""),
                    has_num=bool(body.get("has_num", False)),
                    unit=body.get("unit", ""),
                    default_val=int(body.get("default_val", 1) or 1),
                    anchor=body.get("anchor", ""),
                )
                self._send_json(st)
                return
            if path == "/api/routine/remove":
                self._send_json(slashfocus_core.remove_routine_item(body.get("id", "")))
                return
            if path == "/api/routine/restore":
                self._send_json(slashfocus_core.restore_hidden_routine_items())
                return
            if path == "/api/day/energy":
                self._send_json(slashfocus_core.set_day_energy(body.get("energy", "normal")))
                return
            if path == "/api/books/add":
                st = slashfocus_core.add_book(body.get("title", ""), body.get("author", ""), int(body.get("total_pages", 200) or 200))
                self._send_json(st)
                return
            if path == "/api/books/step":
                sp = body.get("set_page")
                st = slashfocus_core.step_book(
                    body.get("id", ""),
                    delta=int(body.get("delta", 0) or 0) if sp is None else None,
                    set_page=int(sp) if sp is not None else None,
                )
                self._send_json(st)
                return
            if path == "/api/books/remove":
                self._send_json(slashfocus_core.remove_book(body.get("id", "")))
                return
            if path == "/api/curiosities/add":
                self._send_json(slashfocus_core.add_curiosity(body.get("kind", "article"), body.get("title", ""), body.get("url", "")))
                return
            if path == "/api/curiosities/complete":
                self._send_json(slashfocus_core.complete_curiosity(body.get("id", ""), body.get("takeaway", "")))
                return
            if path == "/api/curiosities/remove":
                self._send_json(slashfocus_core.remove_curiosity(body.get("id", "")))
                return
            if path == "/api/social/add":
                self._send_json(slashfocus_core.add_social_action(body.get("channel", "YouTube"), body.get("note", "")))
                return
            if path == "/api/social/remove":
                self._send_json(slashfocus_core.remove_social_action(body.get("id", "")))
                return
            if path == "/api/milestones/toggle":
                self._send_json(slashfocus_core.toggle_custom_milestone(body.get("id", "")))
                return
            if path == "/api/milestones/add":
                st = slashfocus_core.add_custom_milestone(
                    body.get("area", "Social & Output"),
                    body.get("title", ""),
                    body.get("desc", ""),
                    body.get("tier", "silver"),
                )
                self._send_json(st)
                return
            if path == "/api/milestones/remove":
                self._send_json(slashfocus_core.remove_custom_milestone(body.get("id", "")))
                return
            if path == "/api/refuge/add":
                st = slashfocus_core.add_refuge_video(
                    body.get("author", "Alan Watts"),
                    body.get("title", ""),
                    body.get("url", ""),
                    body.get("mood", "hope"),
                )
                self._send_json(st)
                return
            if path == "/api/refuge/remove":
                self._send_json(slashfocus_core.remove_refuge_video(body.get("id", "")))
                return
            if path == "/api/detox/toggle":
                self._send_json(slashfocus_core.toggle_detox_step(body.get("zone_id", ""), body.get("step_id", "")))
                return
            if path == "/api/detox/step/add":
                self._send_json(slashfocus_core.add_detox_step(body.get("zone_id", ""), body.get("text", "")))
                return
            if path == "/api/detox/step/remove":
                self._send_json(slashfocus_core.remove_detox_step(body.get("zone_id", ""), body.get("step_id", "")))
                return
            if path == "/api/detox/zone/add":
                self._send_json(slashfocus_core.add_detox_zone(body.get("title", ""), body.get("tag", "Zone"), body.get("steps", "")))
                return
            if path == "/api/detox/zone/remove":
                self._send_json(slashfocus_core.remove_detox_zone(body.get("zone_id", "")))
                return
            if path == "/api/detox/box/add":
                self._send_json(slashfocus_core.add_detox_box(body.get("label", ""), body.get("hint", "")))
                return
            if path == "/api/detox/box/item":
                self._send_json(slashfocus_core.add_detox_box_item(body.get("box_id", ""), body.get("text", "")))
                return
            if path == "/api/detox/box/item-remove":
                self._send_json(slashfocus_core.remove_detox_box_item(body.get("box_id", ""), int(body.get("index", -1))))
                return
            if path == "/api/detox/box/remove":
                self._send_json(slashfocus_core.remove_detox_box(body.get("box_id", "")))
                return
            if path == "/api/detox/reset-plan":
                self._send_json(slashfocus_core.reset_detox_plan())
                return
            if path == "/api/bypass":
                self._send_json(slashfocus_core.request_bypass(body.get("reason", ""), int(body.get("minutes", 30))))
                return
            self._send_json({"error": "not found"}, 404)
        except ValueError as ve:
            self._send_json({"error": str(ve)}, 400)
        except Exception as e:
            self._send_json({"error": str(e)}, 500)


def main() -> int:
    host, port = _host_port()
    try:
        srv = ThreadingHTTPServer((host, port), SlashFocusHandler)
    except OSError:
        return 0
    HOME_DIR.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(str(os.getpid()), encoding="utf-8")
    threading.Thread(target=guard_loop, daemon=True).start()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    _log(f"SlashFocus Guard listening on http://{host}:{port}/")
    try:
        run_tray_loop(srv, host, port)
    except Exception as exc:
        _log(f"Tray loop unavailable (running headless): {exc!r}")
        print(f"SlashFocus running at http://{host}:{port}/ (Ctrl+C to stop)")
        try:
            while True:
                time.sleep(60)
        except KeyboardInterrupt:
            pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
