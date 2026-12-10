#!/usr/bin/env python3
"""
SlashFocus Core — Zero-Credit Dopamine Gatekeeper Engine for ADHD/AuDHD Devs.

Single source of truth stored in `<SLASHFOCUS_HOME>/slashfocus_state.json` (git-ignored).
Configuration loaded from `config.json` (fallback: `config.example.json`).

CLI usage:
    python slashfocus_core.py status
    python slashfocus_core.py done <body|space|craft> "<concrete proof>"
    python slashfocus_core.py bypass "<reason >= 20 chars>" [minutes]
"""
from __future__ import annotations

import json
import os
import sys
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

APP_DIR = Path(__file__).resolve().parent
HOME_DIR = Path(os.environ.get("SLASHFOCUS_HOME") or (Path.home() / ".slashfocus")).expanduser().resolve()
STATE_PATH = HOME_DIR / "slashfocus_state.json"
CONFIG_PATH = HOME_DIR / "config.json"
APP_CONFIG_PATH = APP_DIR / "config.json"
CONFIG_EXAMPLE_PATH = APP_DIR / "config.example.json"

DEFAULT_QUOTES = [
    {"text": "Action comes first; motivation shows up ten minutes later.", "author": "Zero-Credit Rule"},
    {"text": "Make the floor clear before you try to clear your head.", "author": "SlashFocus"},
    {"text": "You do not need a perfect day. You need three real proofs.", "author": "SlashFocus"},
    {"text": "Friction on distraction beats willpower every single time.", "author": "Ring-0 Principle"},
]


def today_key(dt: datetime | None = None) -> str:
    return (dt or datetime.now()).strftime("%Y-%m-%d")


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def get_config() -> dict[str, Any]:
    for cand in (CONFIG_PATH, APP_CONFIG_PATH, CONFIG_EXAMPLE_PATH):
        if cand.is_file():
            try:
                return json.loads(cand.read_text(encoding="utf-8"))
            except Exception:
                pass
    return {
        "user_name": "",
        "host": "127.0.0.1",
        "port": 7742,
        "contract_days": 14,
        "sleep_window": {"start": "22:30", "end": "05:30"},
        "anti_impulse_seconds": 15,
        "proofs": {
            "body": {"label": "Body — Movement & Calisthenics", "chips": [], "low_energy_chips": []},
            "space": {"label": "Space — Clear Desk or Room", "chips": [], "low_energy_chips": []},
            "craft": {"label": "Craft — 1 Focused 50-Min Work Block", "chips": [], "low_energy_chips": []},
        },
        "blocked_processes": ["steam.exe", "example-game.exe"],
        "blocked_domains": [
            {"pattern": "youtube.com/shorts", "mode": "ALWAYS", "label": "YouTube Shorts (24/7)"},
            {"pattern": "youtube.com", "mode": "POMO_SLEEP", "label": "YouTube (Focus + Sleep)"},
            {"pattern": "instagram.com", "mode": "POMO_SLEEP", "label": "Instagram (Focus + Sleep)"},
            {"pattern": "reddit.com", "mode": "POMO_SLEEP", "label": "Reddit (Focus + Sleep)"},
        ],
        "reset_audio_path": "",
        "room_reset_zones": [],
    }


def get_sleep_window_hm() -> tuple[tuple[int, int], tuple[int, int]]:
    sw = get_config().get("sleep_window") or {}
    def _parse(s: str, default: tuple[int, int]) -> tuple[int, int]:
        try:
            hh, mm = str(s).split(":", 1)
            return int(hh), int(mm)
        except Exception:
            return default
    return _parse(sw.get("start", "22:30"), (22, 30)), _parse(sw.get("end", "05:30"), (5, 30))


def is_sleep_lock(dt: datetime | None = None) -> bool:
    now = dt or datetime.now()
    (sh, sm), (eh, em) = get_sleep_window_hm()
    cur = now.hour * 60 + now.minute
    start = sh * 60 + sm
    end = eh * 60 + em
    if start > end:
        return cur >= start or cur < end
    return start <= cur < end


def get_reset_audio_path() -> Path | None:
    raw = str(get_config().get("reset_audio_path") or "").strip()
    if not raw:
        return None
    p = Path(raw).expanduser()
    return p if p.is_file() else None


def _default_rules(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    rules: list[dict[str, Any]] = []
    for proc in cfg.get("blocked_processes") or []:
        rules.append({
            "id": f"proc_{proc.lower().replace('.', '_')}",
            "kind": "process",
            "pattern": proc,
            "mode": "LOCKED",
            "label": f"Process: {proc}",
            "enabled": True,
            "hits": 0,
            "unlock_requested_at": None,
            "unlock_action": None,
        })
    for dom in cfg.get("blocked_domains") or []:
        pat = str(dom.get("pattern", "")).strip()
        if not pat:
            continue
        rules.append({
            "id": f"dom_{pat.lower().replace('/', '_').replace('.', '_')}",
            "kind": "domain",
            "pattern": pat,
            "mode": str(dom.get("mode", "POMO_SLEEP")).upper(),
            "label": str(dom.get("label") or pat),
            "enabled": True,
            "hits": 0,
            "unlock_requested_at": None,
            "unlock_action": None,
        })
    return rules


def _default_state() -> dict[str, Any]:
    cfg = get_config()
    return {
        "enabled": True,
        "contract_start": today_key(),
        "contract_days": int(cfg.get("contract_days", 14) or 14),
        "days": {},
        "active_pomodoro": None,
        "bypass_until": None,
        "bypass_history": [],
        "rules": _default_rules(cfg),
        "todos": [],
        "journal": [],
        "trackers": [],
        "routine": [
            {"id": "rt_water", "group": "care", "sub": "Morning", "title": "Drink 500ml water on waking", "done_days": {}, "hidden": False},
            {"id": "rt_sun", "group": "care", "sub": "Morning", "title": "5 min natural daylight", "done_days": {}, "hidden": False},
            {"id": "rt_plan", "group": "craft", "sub": "Ignition", "title": "Pick 1 concrete deliverable before opening chats", "done_days": {}, "hidden": False},
            {"id": "rt_shutdown", "group": "night", "sub": "Wind-down", "title": "Close screens before sleep-lock cutoff", "done_days": {}, "hidden": False},
        ],
        "books": [],
        "curiosities": [],
        "social_actions": [],
        "milestones": [],
        "refuge_videos": [],
        "detox_zones": cfg.get("room_reset_zones") or [],
        "detox_boxes": [
            {"id": "box_docs", "label": "DOCUMENTS", "hint": "Mail, receipts, papers", "items": []},
            {"id": "box_cables", "label": "CABLES & TECH", "hint": "Chargers, adapters, dongles", "items": []},
            {"id": "box_donate", "label": "DONATE / REMOVE", "hint": "Things leaving this room", "items": []},
        ],
        "studio": {"backdrop": "bg_rain_studio.jpg", "fx": "rain", "shield": True, "sacred_name": "", "sacred_url": ""},
        "shorts_blocked_total": 0,
    }


def _load_state() -> dict[str, Any]:
    HOME_DIR.mkdir(parents=True, exist_ok=True)
    if STATE_PATH.is_file():
        try:
            data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                base = _default_state()
                for k, v in base.items():
                    data.setdefault(k, v)
                return data
        except Exception:
            pass
    st = _default_state()
    _save_state(st)
    return st


def _save_state(st: dict[str, Any]) -> None:
    HOME_DIR.mkdir(parents=True, exist_ok=True)
    tmp = STATE_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(STATE_PATH)


def _ensure_day(st: dict[str, Any], dkey: str | None = None) -> dict[str, Any]:
    dk = dkey or today_key()
    days = st.setdefault("days", {})
    if dk not in days:
        days[dk] = {
            "date": dk,
            "energy": "normal",
            "proofs": {},
            "pomodoros": [],
            "focus_minutes": 0,
            "shorts_hits": 0,
        }
    return days[dk]


def _proof_keys() -> list[str]:
    cfg = get_config()
    keys = list((cfg.get("proofs") or {}).keys())
    return keys[:3] if keys else ["body", "space", "craft"]


def _active_bypass(st: dict[str, Any]) -> dict[str, Any] | None:
    raw = st.get("bypass_until")
    if not raw:
        return None
    try:
        until = datetime.fromisoformat(raw)
        if datetime.now() < until:
            rem = int((until - datetime.now()).total_seconds() // 60) + 1
            return {"active": True, "until": raw, "remaining_minutes": rem}
    except Exception:
        pass
    st["bypass_until"] = None
    return None


def _compute_streak(st: dict[str, Any]) -> int:
    days = st.get("days") or {}
    pkeys = _proof_keys()
    cur = date.today()
    streak = 0
    for i in range(365):
        dk = (cur - timedelta(days=i)).strftime("%Y-%m-%d")
        d = days.get(dk) or {}
        proofs = d.get("proofs") or {}
        done = sum(1 for k in pkeys if k in proofs)
        if done >= len(pkeys):
            streak += 1
        elif i == 0:
            continue
        else:
            break
    return streak


def _build_heatmap(st: dict[str, Any], weeks: int = 12) -> list[dict[str, Any]]:
    days = st.get("days") or {}
    pkeys = _proof_keys()
    today = date.today()
    total = weeks * 7
    out = []
    for i in range(total - 1, -1, -1):
        d = today - timedelta(days=i)
        dk = d.strftime("%Y-%m-%d")
        rec = days.get(dk) or {}
        done = sum(1 for k in pkeys if k in (rec.get("proofs") or {}))
        out.append({
            "date": dk,
            "done_count": done,
            "focus_minutes": int(rec.get("focus_minutes", 0) or 0),
            "level": min(4, done + (1 if int(rec.get("focus_minutes", 0) or 0) >= 50 else 0)),
        })
    return out


def get_status(include_telemetry: bool = True) -> dict[str, Any]:
    cfg = get_config()
    st = _load_state()
    dk = today_key()
    day = _ensure_day(st, dk)
    pkeys = _proof_keys()
    proofs_done = day.get("proofs") or {}
    done_count = sum(1 for k in pkeys if k in proofs_done)
    missing = [k for k in pkeys if k not in proofs_done]
    bypass = _active_bypass(st)
    sleep = is_sleep_lock()
    enabled = bool(st.get("enabled", True))

    if not enabled:
        mode = "DISABLED"
        unlocked = True
    elif bypass:
        mode = "BYPASS"
        unlocked = True
    elif sleep:
        mode = "SLEEP_LOCK"
        unlocked = False
    elif done_count >= len(pkeys):
        mode = "UNLOCKED"
        unlocked = True
    else:
        mode = "LOCKED"
        unlocked = False

    q_idx = date.today().toordinal() % len(DEFAULT_QUOTES)
    res: dict[str, Any] = {
        "enabled": enabled,
        "mode": mode,
        "unlocked": unlocked,
        "sleep_lock": sleep,
        "date": dk,
        "user_name": cfg.get("user_name") or "",
        "proof_keys": pkeys,
        "proof_defs": cfg.get("proofs") or {},
        "proofs": proofs_done,
        "done_count": done_count,
        "total_proofs": len(pkeys),
        "missing": missing,
        "streak": _compute_streak(st),
        "energy": day.get("energy", "normal"),
        "focus_minutes_today": int(day.get("focus_minutes", 0) or 0),
        "active_pomodoro": st.get("active_pomodoro"),
        "bypass": bypass,
        "rules": st.get("rules") or [],
        "todos": st.get("todos") or [],
        "journal": (st.get("journal") or [])[-20:],
        "trackers": st.get("trackers") or [],
        "routine": st.get("routine") or [],
        "books": st.get("books") or [],
        "curiosities": st.get("curiosities") or [],
        "social_actions": st.get("social_actions") or [],
        "milestones": st.get("milestones") or [],
        "refuge_videos": st.get("refuge_videos") or [],
        "detox_zones": st.get("detox_zones") or [],
        "detox_boxes": st.get("detox_boxes") or [],
        "studio": st.get("studio") or {},
        "quote": DEFAULT_QUOTES[q_idx],
        "shorts_blocked_total": int(st.get("shorts_blocked_total", 0) or 0),
        "sleep_window": cfg.get("sleep_window") or {"start": "22:30", "end": "05:30"},
        "anti_impulse_seconds": int(cfg.get("anti_impulse_seconds", 15) or 15),
    }
    if include_telemetry:
        res["heatmap"] = _build_heatmap(st, weeks=12)
    return res


def get_ext_rules() -> dict[str, Any]:
    st_view = get_status(include_telemetry=False)
    pomo = st_view.get("active_pomodoro")
    pomo_shield = bool(pomo and pomo.get("shield", True))
    domains = []
    for r in st_view.get("rules") or []:
        if r.get("kind") == "domain" and r.get("enabled", True):
            rmode = str(r.get("mode", "POMO_SLEEP")).upper()
            active = (
                rmode == "ALWAYS"
                or (rmode == "LOCKED" and not st_view["unlocked"])
                or (rmode == "SLEEP" and st_view["sleep_lock"])
                or (rmode == "POMO_SLEEP" and (pomo_shield or st_view["sleep_lock"]))
                or (rmode == "POMODORO" and pomo_shield)
            )
            domains.append({"id": r["id"], "pattern": r["pattern"], "mode": rmode, "active": active, "label": r.get("label", r["pattern"])})
    return {
        "mode": st_view["mode"],
        "unlocked": st_view["unlocked"],
        "sleep_lock": st_view["sleep_lock"],
        "pomodoro_active": pomo_shield,
        "domains": domains,
    }


def get_day_detail(date_s: str) -> dict[str, Any]:
    st = _load_state()
    return (st.get("days") or {}).get(date_s) or {"date": date_s, "proofs": {}, "pomodoros": [], "focus_minutes": 0}


def complete_proof(key: str, note: str, photo: str = "", minutes: int = 0) -> dict[str, Any]:
    pkeys = _proof_keys()
    k = key.strip().lower()
    if k not in pkeys:
        raise ValueError(f"Unknown proof key '{key}'. Expected one of: {', '.join(pkeys)}")
    if len(note.strip()) < 4:
        raise ValueError("Zero-Credit Rule: describe the concrete proof you actually completed (at least 4 characters).")
    st = _load_state()
    day = _ensure_day(st)
    day["proofs"][k] = {"note": note.strip(), "photo": photo, "minutes": minutes, "completed_at": _now_iso()}
    if minutes > 0:
        day["focus_minutes"] = int(day.get("focus_minutes", 0) or 0) + minutes
    _save_state(st)
    return get_status(include_telemetry=True)


def request_bypass(reason: str, minutes: int = 30) -> dict[str, Any]:
    if len(reason.strip()) < 20:
        raise ValueError("Audited bypass requires an explicit reason of at least 20 characters.")
    mins = max(5, min(int(minutes or 30), 60))
    st = _load_state()
    until = (datetime.now() + timedelta(minutes=mins)).isoformat(timespec="seconds")
    st["bypass_until"] = until
    st.setdefault("bypass_history", []).append({"ts": _now_iso(), "minutes": mins, "reason": reason.strip()})
    _save_state(st)
    return get_status(include_telemetry=True)


def start_pomodoro(task: str, minutes: int = 25, task_id: Any = None, done_when: str = "", mode: str = "timer", shield: Any = None) -> dict[str, Any]:
    st = _load_state()
    st["active_pomodoro"] = {
        "task": task.strip() or "Focus Block",
        "minutes": max(5, min(int(minutes or 25), 180)),
        "task_id": task_id,
        "done_when": done_when.strip(),
        "mode": mode,
        "shield": True if shield is None else bool(shield),
        "started_at": _now_iso(),
    }
    _save_state(st)
    return get_status(include_telemetry=False)


def convert_to_flow() -> dict[str, Any]:
    st = _load_state()
    if st.get("active_pomodoro"):
        st["active_pomodoro"]["mode"] = "flow"
        _save_state(st)
    return get_status(include_telemetry=False)


def stop_pomodoro(completed: bool = False) -> dict[str, Any]:
    st = _load_state()
    active = st.get("active_pomodoro")
    if active and completed:
        day = _ensure_day(st)
        mins = int(active.get("minutes", 25) or 25)
        day["focus_minutes"] = int(day.get("focus_minutes", 0) or 0) + mins
        day.setdefault("pomodoros", []).append({"task": active.get("task"), "minutes": mins, "completed_at": _now_iso()})
    st["active_pomodoro"] = None
    _save_state(st)
    return get_status(include_telemetry=True)


def log_pomodoro(task: str, minutes: int = 25) -> dict[str, Any]:
    st = _load_state()
    day = _ensure_day(st)
    mins = max(1, int(minutes or 25))
    day["focus_minutes"] = int(day.get("focus_minutes", 0) or 0) + mins
    day.setdefault("pomodoros", []).append({"task": task.strip() or "Focus", "minutes": mins, "completed_at": _now_iso()})
    _save_state(st)
    return get_status(include_telemetry=True)


def update_studio_prefs(sacred_name: Any = None, sacred_url: Any = None, backdrop: Any = None, fx: Any = None, shield: Any = None) -> dict[str, Any]:
    st = _load_state()
    studio = st.setdefault("studio", {})
    for k, v in (("sacred_name", sacred_name), ("sacred_url", sacred_url), ("backdrop", backdrop), ("fx", fx), ("shield", shield)):
        if v is not None:
            studio[k] = v
    _save_state(st)
    return get_status(include_telemetry=False)


def toggle_active_shield(enabled: bool) -> dict[str, Any]:
    st = _load_state()
    if st.get("active_pomodoro"):
        st["active_pomodoro"]["shield"] = bool(enabled)
    st.setdefault("studio", {})["shield"] = bool(enabled)
    _save_state(st)
    return get_status(include_telemetry=False)


def log_shorts_hit() -> dict[str, Any]:
    st = _load_state()
    st["shorts_blocked_total"] = int(st.get("shorts_blocked_total", 0) or 0) + 1
    day = _ensure_day(st)
    day["shorts_hits"] = int(day.get("shorts_hits", 0) or 0) + 1
    _save_state(st)
    return {"status": "logged", "shorts_blocked_total": st["shorts_blocked_total"]}


def log_rule_hit(pattern: str) -> dict[str, Any]:
    st = _load_state()
    low = pattern.strip().lower()
    for r in st.get("rules") or []:
        if str(r.get("pattern", "")).lower() == low:
            r["hits"] = int(r.get("hits", 0) or 0) + 1
            break
    _save_state(st)
    return {"status": "logged", "pattern": pattern}


def add_rule(kind: str, pattern: str, mode: str = "POMO_SLEEP", label: str = "") -> dict[str, Any]:
    pat = pattern.strip()
    if not pat:
        raise ValueError("Rule pattern cannot be empty.")
    st = _load_state()
    st.setdefault("rules", []).append({
        "id": f"rule_{uuid.uuid4().hex[:8]}",
        "kind": "process" if kind == "process" else "domain",
        "pattern": pat,
        "mode": mode.upper(),
        "label": label.strip() or pat,
        "enabled": True,
        "hits": 0,
        "unlock_requested_at": None,
        "unlock_action": None,
    })
    _save_state(st)
    return get_status(include_telemetry=False)


def enable_rule(rule_id: str) -> dict[str, Any]:
    st = _load_state()
    for r in st.get("rules") or []:
        if r.get("id") == rule_id:
            r["enabled"] = True
            r["unlock_requested_at"] = None
            r["unlock_action"] = None
    _save_state(st)
    return get_status(include_telemetry=False)


def request_rule_unlock(rule_id: str, action: str = "remove") -> dict[str, Any]:
    st = _load_state()
    for r in st.get("rules") or []:
        if r.get("id") == rule_id:
            r["unlock_requested_at"] = _now_iso()
            r["unlock_action"] = action
    _save_state(st)
    return get_status(include_telemetry=False)


def confirm_rule_unlock(rule_id: str) -> dict[str, Any]:
    cfg = get_config()
    wait_s = int(cfg.get("anti_impulse_seconds", 15) or 15)
    st = _load_state()
    rules = st.get("rules") or []
    for idx, r in enumerate(rules):
        if r.get("id") == rule_id:
            req_at = r.get("unlock_requested_at")
            if not req_at:
                raise ValueError("Request unlock first to start the anti-impulse cooldown.")
            elapsed = (datetime.now() - datetime.fromisoformat(req_at)).total_seconds()
            if elapsed < wait_s:
                raise ValueError(f"Anti-impulse cooldown active: wait {int(wait_s - elapsed) + 1}s.")
            if r.get("unlock_action") == "disable":
                r["enabled"] = False
                r["unlock_requested_at"] = None
            else:
                rules.pop(idx)
            break
    _save_state(st)
    return get_status(include_telemetry=False)


def add_todo_task(title: str, category: str = "General", priority: str = "Medium", minutes: int = 25, done_when: str = "") -> dict[str, Any]:
    if not title.strip():
        raise ValueError("Task title is required.")
    st = _load_state()
    todos = st.setdefault("todos", [])
    nid = max((int(t.get("id", 0)) for t in todos), default=0) + 1
    todos.append({"id": nid, "title": title.strip(), "category": category, "priority": priority, "minutes": minutes, "done_when": done_when, "done": False, "created_at": _now_iso()})
    _save_state(st)
    return get_status(include_telemetry=False)


def toggle_todo_task(task_id: int) -> dict[str, Any]:
    st = _load_state()
    for t in st.get("todos") or []:
        if int(t.get("id", 0)) == task_id:
            t["done"] = not bool(t.get("done"))
            break
    _save_state(st)
    return get_status(include_telemetry=False)


def complete_todo_mission(task_id: int) -> dict[str, Any]:
    st = _load_state()
    for t in st.get("todos") or []:
        if int(t.get("id", 0)) == task_id:
            t["done"] = True
            break
    _save_state(st)
    return get_status(include_telemetry=False)


def delete_todo_task(task_id: int) -> dict[str, Any]:
    st = _load_state()
    st["todos"] = [t for t in (st.get("todos") or []) if int(t.get("id", 0)) != task_id]
    _save_state(st)
    return get_status(include_telemetry=False)


def add_journal_entry(text: str, mood: str = "clear", tag: str = "note") -> dict[str, Any]:
    if not text.strip():
        raise ValueError("Journal entry cannot be empty.")
    st = _load_state()
    st.setdefault("journal", []).append({"id": uuid.uuid4().hex[:8], "ts": _now_iso(), "text": text.strip(), "mood": mood, "tag": tag})
    _save_state(st)
    return get_status(include_telemetry=False)


def add_tracker(horizon: str, title: str, target: int = 1, unit: str = "", auto_metric: str = "manual") -> dict[str, Any]:
    st = _load_state()
    st.setdefault("trackers", []).append({"id": uuid.uuid4().hex[:8], "horizon": horizon, "title": title.strip(), "target": max(1, target), "current": 0, "unit": unit, "auto_metric": auto_metric})
    _save_state(st)
    return get_status(include_telemetry=False)


def step_tracker(tid: str, delta: int = 1) -> dict[str, Any]:
    st = _load_state()
    for tr in st.get("trackers") or []:
        if tr.get("id") == tid:
            tr["current"] = max(0, int(tr.get("current", 0)) + delta)
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_tracker(tid: str) -> dict[str, Any]:
    st = _load_state()
    st["trackers"] = [tr for tr in (st.get("trackers") or []) if tr.get("id") != tid]
    _save_state(st)
    return get_status(include_telemetry=False)


def toggle_routine_item(rid: str, value: int | None = None, done: Any = None) -> dict[str, Any]:
    st = _load_state()
    dk = today_key()
    for r in st.get("routine") or []:
        if r.get("id") == rid:
            dd = r.setdefault("done_days", {})
            if done is not None:
                dd[dk] = bool(done)
            elif value is not None:
                dd[dk] = value
            else:
                dd[dk] = not bool(dd.get(dk))
    _save_state(st)
    return get_status(include_telemetry=False)


def add_routine_item(group: str, sub: str, title: str, has_num: bool = False, unit: str = "", default_val: int = 1, anchor: str = "") -> dict[str, Any]:
    st = _load_state()
    st.setdefault("routine", []).append({"id": f"rt_{uuid.uuid4().hex[:8]}", "group": group, "sub": sub, "title": title.strip(), "has_num": has_num, "unit": unit, "default_val": default_val, "anchor": anchor, "done_days": {}, "hidden": False})
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_routine_item(rid: str) -> dict[str, Any]:
    st = _load_state()
    for r in st.get("routine") or []:
        if r.get("id") == rid:
            r["hidden"] = True
    _save_state(st)
    return get_status(include_telemetry=False)


def restore_hidden_routine_items() -> dict[str, Any]:
    st = _load_state()
    for r in st.get("routine") or []:
        r["hidden"] = False
    _save_state(st)
    return get_status(include_telemetry=False)


def set_day_energy(energy: str) -> dict[str, Any]:
    st = _load_state()
    day = _ensure_day(st)
    day["energy"] = energy if energy in ("low", "normal", "high") else "normal"
    _save_state(st)
    return get_status(include_telemetry=False)


def add_book(title: str, author: str = "", total_pages: int = 200) -> dict[str, Any]:
    st = _load_state()
    st.setdefault("books", []).append({"id": uuid.uuid4().hex[:8], "title": title.strip(), "author": author.strip(), "page": 0, "total_pages": max(1, total_pages)})
    _save_state(st)
    return get_status(include_telemetry=False)


def step_book(bid: str, delta: int | None = 0, set_page: int | None = None) -> dict[str, Any]:
    st = _load_state()
    for b in st.get("books") or []:
        if b.get("id") == bid:
            if set_page is not None:
                b["page"] = max(0, min(b["total_pages"], set_page))
            else:
                b["page"] = max(0, min(b["total_pages"], int(b.get("page", 0)) + int(delta or 0)))
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_book(bid: str) -> dict[str, Any]:
    st = _load_state()
    st["books"] = [b for b in (st.get("books") or []) if b.get("id") != bid]
    _save_state(st)
    return get_status(include_telemetry=False)


def add_curiosity(kind: str, title: str, url: str = "") -> dict[str, Any]:
    st = _load_state()
    st.setdefault("curiosities", []).append({"id": uuid.uuid4().hex[:8], "kind": kind, "title": title.strip(), "url": url.strip(), "done": False, "takeaway": ""})
    _save_state(st)
    return get_status(include_telemetry=False)


def complete_curiosity(cid: str, takeaway: str = "") -> dict[str, Any]:
    st = _load_state()
    for c in st.get("curiosities") or []:
        if c.get("id") == cid:
            c["done"] = True
            c["takeaway"] = takeaway.strip()
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_curiosity(cid: str) -> dict[str, Any]:
    st = _load_state()
    st["curiosities"] = [c for c in (st.get("curiosities") or []) if c.get("id") != cid]
    _save_state(st)
    return get_status(include_telemetry=False)


def add_social_action(channel: str, note: str) -> dict[str, Any]:
    st = _load_state()
    st.setdefault("social_actions", []).append({"id": uuid.uuid4().hex[:8], "ts": _now_iso(), "channel": channel, "note": note.strip()})
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_social_action(sid: str) -> dict[str, Any]:
    st = _load_state()
    st["social_actions"] = [s for s in (st.get("social_actions") or []) if s.get("id") != sid]
    _save_state(st)
    return get_status(include_telemetry=False)


def add_custom_milestone(area: str, title: str, desc: str = "", tier: str = "silver") -> dict[str, Any]:
    st = _load_state()
    st.setdefault("milestones", []).append({"id": uuid.uuid4().hex[:8], "area": area, "title": title.strip(), "desc": desc.strip(), "tier": tier, "done": False})
    _save_state(st)
    return get_status(include_telemetry=False)


def toggle_custom_milestone(mid: str) -> dict[str, Any]:
    st = _load_state()
    for m in st.get("milestones") or []:
        if m.get("id") == mid:
            m["done"] = not bool(m.get("done"))
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_custom_milestone(mid: str) -> dict[str, Any]:
    st = _load_state()
    st["milestones"] = [m for m in (st.get("milestones") or []) if m.get("id") != mid]
    _save_state(st)
    return get_status(include_telemetry=False)


def add_refuge_video(author: str, title: str, url: str, mood: str = "hope") -> dict[str, Any]:
    st = _load_state()
    st.setdefault("refuge_videos", []).append({"id": uuid.uuid4().hex[:8], "author": author, "title": title.strip(), "url": url.strip(), "mood": mood})
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_refuge_video(vid: str) -> dict[str, Any]:
    st = _load_state()
    st["refuge_videos"] = [v for v in (st.get("refuge_videos") or []) if v.get("id") != vid]
    _save_state(st)
    return get_status(include_telemetry=False)


def toggle_detox_step(zone_id: str, step_id: str) -> dict[str, Any]:
    st = _load_state()
    for z in st.get("detox_zones") or []:
        if z.get("id") == zone_id:
            for s in z.get("steps") or []:
                if s.get("id") == step_id:
                    s["done"] = not bool(s.get("done"))
    _save_state(st)
    return get_status(include_telemetry=False)


def add_detox_step(zone_id: str, text: str) -> dict[str, Any]:
    st = _load_state()
    for z in st.get("detox_zones") or []:
        if z.get("id") == zone_id:
            z.setdefault("steps", []).append({"id": f"st_{uuid.uuid4().hex[:6]}", "text": text.strip(), "done": False})
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_detox_step(zone_id: str, step_id: str) -> dict[str, Any]:
    st = _load_state()
    for z in st.get("detox_zones") or []:
        if z.get("id") == zone_id:
            z["steps"] = [s for s in (z.get("steps") or []) if s.get("id") != step_id]
    _save_state(st)
    return get_status(include_telemetry=False)


def add_detox_zone(title: str, tag: str = "Zone", steps: str = "") -> dict[str, Any]:
    st = _load_state()
    step_objs = [{"id": f"st_{uuid.uuid4().hex[:6]}", "text": ln.strip(), "done": False} for ln in steps.splitlines() if ln.strip()]
    st.setdefault("detox_zones", []).append({"id": f"dz_{uuid.uuid4().hex[:6]}", "tag": tag, "title": title.strip(), "steps": step_objs})
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_detox_zone(zone_id: str) -> dict[str, Any]:
    st = _load_state()
    st["detox_zones"] = [z for z in (st.get("detox_zones") or []) if z.get("id") != zone_id]
    _save_state(st)
    return get_status(include_telemetry=False)


def add_detox_box(label: str, hint: str = "") -> dict[str, Any]:
    st = _load_state()
    st.setdefault("detox_boxes", []).append({"id": f"box_{uuid.uuid4().hex[:6]}", "label": label.strip(), "hint": hint.strip(), "items": []})
    _save_state(st)
    return get_status(include_telemetry=False)


def add_detox_box_item(box_id: str, text: str) -> dict[str, Any]:
    st = _load_state()
    for b in st.get("detox_boxes") or []:
        if b.get("id") == box_id and text.strip():
            b.setdefault("items", []).append(text.strip())
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_detox_box_item(box_id: str, index: int) -> dict[str, Any]:
    st = _load_state()
    for b in st.get("detox_boxes") or []:
        if b.get("id") == box_id:
            items = b.get("items") or []
            if 0 <= index < len(items):
                items.pop(index)
    _save_state(st)
    return get_status(include_telemetry=False)


def remove_detox_box(box_id: str) -> dict[str, Any]:
    st = _load_state()
    st["detox_boxes"] = [b for b in (st.get("detox_boxes") or []) if b.get("id") != box_id]
    _save_state(st)
    return get_status(include_telemetry=False)


def reset_detox_plan() -> dict[str, Any]:
    st = _load_state()
    for z in st.get("detox_zones") or []:
        for s in z.get("steps") or []:
            s["done"] = False
    _save_state(st)
    return get_status(include_telemetry=False)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    cmd = (args[0] if args else "status").lower()
    if cmd == "status":
        print(json.dumps(get_status(include_telemetry=False), indent=2, ensure_ascii=False))
        return 0
    if cmd == "done" and len(args) >= 3:
        st = complete_proof(args[1], " ".join(args[2:]))
        print(f"Logged proof '{args[1]}' -> {st['done_count']}/{st['total_proofs']} ({st['mode']})")
        return 0
    if cmd == "bypass" and len(args) >= 2:
        mins = int(args[2]) if len(args) >= 3 and args[2].isdigit() else 30
        st = request_bypass(args[1], mins)
        print(f"Audited bypass active ({mins}m) -> mode={st['mode']}")
        return 0
    print("Usage: python slashfocus_core.py [status | done <key> <proof> | bypass <reason> [minutes]]")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
