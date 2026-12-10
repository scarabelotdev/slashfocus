#!/usr/bin/env python3
"""
SlashFocus — AI CLI SessionStart Gatekeeper Hook

1. Resolves SLASHFOCUS_HOME (defaults to this repository's root directory).
2. Ensures slashfocus_guard.py is running silently on the configured local port.
3. Reads live Zero-Credit status from slashfocus_state.json.
4. Prints a compact JSON system-message payload for AI coding CLIs so the assistant
   holds your Zero-Credit contract (3 daily proofs: body, space, craft) and Sleep Lock.
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(os.environ.get("SLASHFOCUS_HOME") or Path(__file__).resolve().parent.parent).resolve()
sys.path.insert(0, str(ROOT_DIR))
import slashfocus_core  # noqa: E402

GUARD_PY = ROOT_DIR / "slashfocus_guard.py"


def _port_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.4):
            return True
    except OSError:
        return False


def _ensure_guard(host: str, port: int) -> str:
    if _port_open(host, port):
        return "online"
    if not GUARD_PY.is_file():
        return "missing"
    try:
        exe = sys.executable
        kwargs: dict = {
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "close_fds": True,
        }
        if sys.platform == "win32":
            pyw = shutil.which("pythonw")
            if pyw:
                exe = pyw
            kwargs["creationflags"] = 0x00000008 | 0x08000000  # DETACHED_PROCESS | CREATE_NO_WINDOW
        else:
            kwargs["start_new_session"] = True
        subprocess.Popen([exe, str(GUARD_PY)], **kwargs)
        return "started"
    except Exception:
        return "offline"


def main() -> int:
    cfg = slashfocus_core.get_config()
    host = str(cfg.get("host") or "127.0.0.1")
    port = int(cfg.get("port") or 7742)
    url = f"http://{host}:{port}"

    guard_st = _ensure_guard(host, port)
    st = slashfocus_core.get_status(include_telemetry=False)
    missing = ", ".join(st["missing"]) if st["missing"] else "NONE"
    sleep_cfg = cfg.get("sleep_window") or {}
    sleep_start = str(sleep_cfg.get("start") or "22:30")
    sleep_end = str(sleep_cfg.get("end") or "05:30")

    if st["mode"] == "SLEEP_LOCK":
        msg = (
            f"[SLASHFOCUS | Guard:{guard_st} | SLEEP_LOCK {sleep_start}-{sleep_end}] "
            "Night cutoff is active. Decline starting new features, games, or side projects; "
            f"calmly remind the user to close screens and get real sleep. Dashboard: {url}"
        )
    elif not st["unlocked"]:
        msg = (
            f"[SLASHFOCUS | Guard:{guard_st} | LOCKED {st['done_count']}/3 | Missing: {missing} | Streak:{st['stats']['streak']}d] "
            "ZERO-CREDIT RULE ACTIVE: decline starting blocked leisure projects or new shiny side-projects until "
            "all 3 daily physical proofs (body, space, craft) are logged in slashfocus_state.json. "
            f"Ask directly which proof is missing and help log it via `slashfocus_core.py done <key> <proof>` or {url}."
        )
    else:
        msg = (
            f"[SLASHFOCUS | Guard:{guard_st} | {st['mode']} {st['done_count']}/3 | Streak:{st['stats']['streak']}d | Shorts blocked:{st['total_shorts_blocked']}] "
            f"Today's 3/3 proofs are verified — guilt-free building unlocked (automatic sleep cutoff at {sleep_start}). Dashboard: {url}"
        )

    print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
