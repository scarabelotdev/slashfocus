# slashfocus

Local Windows process blocker, YouTube Shorts Manifest V3 extension, AI CLI hook, and local HTTP dashboard (`127.0.0.1:7742`).

Configured distractions stay blocked each day until three concrete checklist entries (`body`, `space`, `craft` in `config.json`) are logged into `slashfocus_state.json`. Editing active rules enforces a cooldown timer (`anti_impulse_seconds`), and temporary bypasses require a logged reason of at least 20 characters.

![slashfocus dashboard](assets/preview.png)

## Components

- `slashfocus_core.py` — state machine (`LOCKED`, `UNLOCKED`, `POMODORO`, `SLEEP_LOCK`), daily checklist tracking, streak history, and audited bypass logging.
- `slashfocus_guard.py` — user-mode Win32 system tray icon (`ctypes`, no `pywin32`), process poller, and stdlib HTTP server on `127.0.0.1:7742` serving `dashboard.html` and `/api/ext-rules`.
- `extensions/youtube-shorts-blocker/` — Manifest V3 extension hiding Shorts shelves and syncing blocked domains from `http://127.0.0.1:7742/api/ext-rules`.
- `hooks/ai_agent_gatekeeper.py` — optional hook script that exposes current lock state to AI coding CLIs at session/prompt boundaries.

## Setup

Prebuilt bundles are available under [Releases](https://github.com/scarabelotdev/slashfocus/releases), or run from source:

```powershell
git clone https://github.com/scarabelotdev/slashfocus.git
cd slashfocus
pip install -r requirements.txt
copy config.example.json config.json

python slashfocus_guard.py
```

Load the Chromium extension via `chrome://extensions` -> **Developer mode** -> **Load unpacked** -> `extensions/youtube-shorts-blocker`.

## CLI Usage

```powershell
python slashfocus_core.py status
python slashfocus_core.py done body "20 push-ups + 15m walk"
python slashfocus_core.py pomodoro 25 "Refactor parser"
python slashfocus_core.py bypass "Production hotfix testing" 30
```

## Caveats

- Process termination runs in standard user mode (not a kernel driver). Processes launched as Administrator require `slashfocus_guard.py` to run elevated as well.
- If the local daemon is stopped, the browser extension falls back to blocking `youtube.com/shorts` only.

## License

MIT — see [LICENSE](LICENSE).
