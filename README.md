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

> **Zero-credit dopamine gatekeeper for ADHD devs: Ring-0 Windows process locker + 24/7 YouTube Shorts Manifest V3 blocker + AI CLI gatekeeper hook + GitHub-style streak PWA dashboard.**

![SlashFocus Dashboard](assets/preview.png)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Zero Electron](https://img.shields.io/badge/Footprint-~20%20MB%20RAM-emerald.svg)](#architecture)

Traditional focus blockers fail ADHD/AuDHD developers because you can disable them in one impulsive click—or negotiate yourself into "rewarding intention instead of execution." **`slashfocus`** enforces a **Zero-Credit Rule**: games and high-dopamine distractions stay locked every day until you log **3 concrete physical/craft proofs** (`body`, `space`, `craft`), with an anti-impulse cooldown on rule edits and an automatic sleep-lock window.

---

## Architecture

```mermaid
flowchart LR
    C[config.json\nProofs · Processes · Domains · Sleep Window] --> Core[slashfocus_core.py\nZero-Credit State Engine]
    Core --> Guard[slashfocus_guard.py\nWin32 Tray · Process Guard · HTTP API :7742]
    Guard --> PWA[PWA Cockpit\nHeatmap · Pomodoro · Room Reset]
    Guard -->|GET /api/ext-rules| Ext[Chromium MV3 Extension\n24/7 YouTube Shorts Blocker]
    Core --> Hook[hooks/ai_agent_gatekeeper.py\nAI Coding CLI Gatekeeper Hook]
```

---

## Key Features

- **Zero-Credit Daily Gate (`3/3` Proofs):** Configure your 3 daily non-negotiables (`body`, `space`, `craft` in [`config.example.json`](config.example.json)). Until all 3 concrete proofs are logged, `mode = LOCKED`.
- **Native Win32 Process Locker + System Tray (~20 MB RAM):** Pure Python stdlib `ctypes` tray icon (`slashfocus_guard.py`) enforcing `LOCKED`, `POMODORO`, `SLEEP`, and `ALWAYS` rules—zero Electron, zero pywin32 bloat.
- **24/7 YouTube Shorts Blocker ([`extensions/youtube-shorts-blocker`](extensions/youtube-shorts-blocker)):** Minimalist Manifest V3 extension that removes Shorts shelves and syncs live domain rules from `http://127.0.0.1:7742/api/ext-rules`.
- **AI Coding CLI Hook ([`hooks/ai_agent_gatekeeper.py`](hooks/ai_agent_gatekeeper.py)):** Injects your real lock state into AI coding CLIs (`SessionStart` / `UserPromptSubmit`) so even your AI assistant won't let you procrastinate on side quests while `LOCKED`.
- **Anti-Impulse Friction:** Editing or disabling an active lock requires a mandatory cooldown timer (`anti_impulse_seconds`), and temporary bypasses require an audited reason (`>= 20` characters).

---

## Quickstart

```powershell
git clone https://github.com/scarabelotdev/slashfocus.git
cd slashfocus
pip install -r requirements.txt
copy config.example.json config.json

# Start tray daemon + process locker + PWA dashboard (http://127.0.0.1:7742)
python slashfocus_guard.py
```

Or use the CLI directly:

```powershell
python slashfocus_core.py status
python slashfocus_core.py done body "20 slow push-ups + 15m outdoor walk"
python slashfocus_core.py bypass "Testing critical production hotfix deploy" 30
```

### Load the Browser Extension (Chrome / Edge / Brave / Thorium)
1. Open `chrome://extensions` and enable **Developer mode**.
2. Click **Load unpacked** and select `extensions/youtube-shorts-blocker`.

## License

MIT — see [LICENSE](LICENSE).
