<p align="right">
  <img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> <strong>EN</strong>
  &nbsp;·&nbsp;
  <a href="./README.pt-BR.md"><img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> PT-BR</a>
  &nbsp;·&nbsp;
  <a href="./README.ja.md"><img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> 日本語</a>
  &nbsp;·&nbsp;
  <a href="./README.zh-CN.md"><img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> 中文</a>
</p>

# slashfocus

**Zero-credit dopamine gatekeeper for ADHD devs: Ring-0 Windows process locker + 24/7 YouTube Shorts Manifest V3 blocker + AI CLI gatekeeper hook + GitHub-style streak PWA dashboard.**

Traditional focus blockers fail ADHD/AuDHD developers because you can toggle them off in one impulsive click — or negotiate yourself into rewarding *intention* instead of *execution*. **slashfocus** enforces a strict **Zero-Credit Rule**: games and high-dopamine distractions stay locked every morning until you log **3 concrete physical/craft proofs** (`body`, `space`, `craft`), with an anti-impulse cooldown on rule edits and an automatic sleep-lock window.

![slashfocus preview](assets/preview.png)

---

## Why slashfocus?

Willpower is unreliable at 11 PM or right after a frustrating bug. Instead of nagging notifications, **slashfocus** pairs a ~20 MB native Win32 process locker with a browser Shorts blocker and an AI CLI hook so every surface of your workstation respects the same single source of truth.

| Dimension | slashfocus | Typical Commercial Focus Blockers |
| :--- | :--- | :--- |
| **Unlock Model** | **Zero-Credit (`3/3` concrete daily proofs)** | Timer-only or honour-system toggle |
| **Process Locker** | Pure Python stdlib `ctypes` Win32 tray (~20 MB RAM) | Heavy Electron app (250–500 MB RAM) |
| **YouTube Shorts** | 24/7 Manifest V3 extension synced via `:7742` | Blocks all of YouTube or easily disabled |
| **AI Agent Integration** | Built-in `SessionStart` / `UserPromptSubmit` gatekeeper hook | None (agents happily code side-quests while locked) |
| **Anti-Impulse Friction** | Mandatory cooldown on edits + audited `>=20 char` bypasses | Instant 1-click disable |
| **Cost & Telemetry** | **100% Free, MIT, Local-Only** | $30–$90/yr subscription + cloud account |

---

## Architecture

```mermaid
flowchart LR
    C["config.json\nProofs · Processes · Domains · Sleep Window"] --> Core["slashfocus_core.py\nZero-Credit State Engine"]
    Core --> Guard["slashfocus_guard.py\nWin32 Tray · Process Guard · HTTP API :7742"]
    Guard --> PWA["PWA Cockpit\nHeatmap · Pomodoro · Room Reset"]
    Guard -->|"GET /api/ext-rules"| Ext["Chromium MV3 Extension\n24/7 YouTube Shorts Blocker"]
    Core --> Hook["hooks/ai_agent_gatekeeper.py\nAI Coding CLI Gatekeeper Hook"]
```

- **`slashfocus_core.py`** — Single source of truth for daily proofs (`body`, `space`, `craft`), lock state (`LOCKED`, `UNLOCKED`, `POMODORO`, `SLEEP_LOCK`), streak heatmap history, and audited temporary bypasses.
- **`slashfocus_guard.py`** — Native Win32 system tray daemon + process watchdog + local HTTP server (`http://127.0.0.1:7742`) serving the PWA dashboard and `/api/ext-rules`.
- **`extensions/youtube-shorts-blocker/`** — Minimal Manifest V3 extension hiding Shorts shelves and syncing active domain rules every few seconds.
- **`hooks/ai_agent_gatekeeper.py`** — Injects real lock status into AI coding CLIs so your assistant refuses to open game/side-project code while you are still `LOCKED`.

---

## CLI Commands & Modes

| Command | Description |
| :--- | :--- |
| `python slashfocus_guard.py` | Launch Win32 tray daemon + process locker + PWA cockpit (`http://127.0.0.1:7742`) |
| `python slashfocus_core.py status` | Show current mode (`LOCKED` / `UNLOCKED` / `SLEEP_LOCK`), proofs logged & active streak |
| `python slashfocus_core.py done <key> "<proof>"` | Log a real completed proof (`body`, `space`, or `craft`) with timestamped evidence |
| `python slashfocus_core.py bypass "<reason>" 30` | Request an audited 30-minute bypass (requires explicit reason >= 20 chars) |
| `python slashfocus_core.py pomodoro 25 "<task>"` | Start a strict 25-minute Pomodoro block enforcing `POMODORO` domain/process rules |

---

## Quickstart

```powershell
git clone https://github.com/scarabelotdev/slashfocus.git
cd slashfocus
pip install -r requirements.txt
copy config.example.json config.json

# Launch tray daemon + process locker + PWA dashboard
python slashfocus_guard.py
```

### Load the Browser Extension (Chrome / Edge / Brave / Thorium)
1. Open `chrome://extensions` and enable **Developer mode**.
2. Click **Load unpacked** and select `extensions/youtube-shorts-blocker`.

---

## Configuration (`config.json`)

Customize your copied `config.json` to match your own routine:
- **`proofs`**: Define your 3 daily non-negotiables (defaults: `body`, `space`, `craft`).
- **`blocked_processes`**: List `.exe` names locked while `LOCKED`, `POMODORO`, or `SLEEP_LOCK` (e.g. game launchers or side-project editors).
- **`sleep_window`**: Automatic overnight lock window (e.g. `22:30`–`05:30`) to guard recovery sleep.
- **`anti_impulse_seconds`**: Mandatory wait window before weakening any active protection rule.

---

## Troubleshooting

- **Browser extension says offline:** Ensure `python slashfocus_guard.py` is running on `127.0.0.1:7742`. Even when offline, the extension still blocks YouTube Shorts 24/7 by default.
- **Process won't terminate:** Elevated (Administrator) game launchers require running `slashfocus_guard.py` at the same privilege level.
- **Need to start clean:** Delete your local `slashfocus_state.json` (always gitignored) to reset history.

---

## License

MIT License — see [LICENSE](LICENSE).
