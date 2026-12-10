<p align="right">
  <a href="./README.md"><img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> EN</a>
  &nbsp;·&nbsp;
  <a href="./README.pt-BR.md"><img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> PT-BR</a>
  &nbsp;·&nbsp;
  <a href="./README.ja.md"><img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> 日本語</a>
  &nbsp;·&nbsp;
  <img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> <strong>中文</strong>
</p>

# slashfocus

**面向 ADHD 开发者的零信用多巴胺守门员：Win32 进程锁 + 24/7 YouTube Shorts MV3 屏蔽扩展 + AI CLI 守卫钩子 + GitHub 风格打卡 PWA 面板。**

传统专注工具之所以失效，是因为冲动时一键就能关掉。**slashfocus** 强制执行**零信用原则**：每天必须提交 **3 项真实行动证明**（`body`、`space`、`craft`）才能解锁游戏与高多巴胺分心应用，并附带反冲动冷却期与夜间睡眠锁。

![slashfocus preview](assets/preview.png)

---

## 为什么选择 slashfocus？

用约 20 MB 原生 Win32 托盘守护进程、浏览器扩展与 AI CLI 钩子共享同一份本地状态，让整台电脑在专注期与睡眠期彻底对齐。

| 对比项 | slashfocus | 常见商业专注软件 |
| :--- | :--- | :--- |
| **解锁机制** | **零信用（每日 3/3 行动证明）** | 纯计时或轻松关闭 |
| **进程守护** | 纯 Python `ctypes` Win32 托盘（~20 MB） | 臃肿 Electron（250–500 MB） |
| **YouTube Shorts** | MV3 扩展同步 `:7742` 全天候屏蔽 | 粗暴封禁全站 |
| **AI 助手联动** | `SessionStart` 钩子阻止锁定时开小差 | 无 |
| **费用与隐私** | **完全免费 · MIT · 纯本地** | 付费订阅 + 云端账号 |

---

## 系统架构

```mermaid
flowchart LR
    C["config.json\nProofs · Processes · Domains · Sleep Window"] --> Core["slashfocus_core.py\nZero-Credit State Engine"]
    Core --> Guard["slashfocus_guard.py\nWin32 Tray · Process Guard · HTTP API :7742"]
    Guard --> PWA["PWA Cockpit\nHeatmap · Pomodoro · Room Reset"]
    Guard -->|"GET /api/ext-rules"| Ext["Chromium MV3 Extension\n24/7 YouTube Shorts Blocker"]
    Core --> Hook["hooks/ai_agent_gatekeeper.py\nAI Coding CLI Gatekeeper Hook"]
```

- **`slashfocus_core.py`** — 状态机核心，管理每日证明、连续打卡与审计临时放行。
- **`slashfocus_guard.py`** — Win32 系统托盘 + 进程守卫 + 本地 `:7742` PWA 与规则接口。
- **`extensions/youtube-shorts-blocker/`** — 极简 MV3 扩展，全天候移除 Shorts 并同步规则。
- **`hooks/ai_agent_gatekeeper.py`** — 向 AI 编程 CLI 注入真实锁定状态。

---

## 常用命令

| 命令 | 说明 |
| :--- | :--- |
| `python slashfocus_guard.py` | 启动托盘进程锁与本地 PWA（`http://127.0.0.1:7742`） |
| `python slashfocus_core.py status` | 查看当前模式与今日完成度 |
| `python slashfocus_core.py done <key> "<proof>"` | 记录已完成的具体证明 |
| `python slashfocus_core.py bypass "<reason>" 30` | 申请带审计理由（>=20字）的 30 分钟临时放行 |
| `python slashfocus_core.py pomodoro 25 "<task>"` | 开启 25 分钟严格番茄钟 |

---

## 快速开始

```powershell
git clone https://github.com/scarabelotdev/slashfocus.git
cd slashfocus
pip install -r requirements.txt
copy config.example.json config.json
python slashfocus_guard.py
```

---

## 自定义配置（`config.json`）

可在 `config.json` 中自由调整每日 3 项必做（`proofs`）、受限进程列表（`blocked_processes`）、睡眠锁时段（`sleep_window`）以及反冲动冷却秒数（`anti_impulse_seconds`）。

---

## 常见问题

- **扩展显示离线：** 确认 `slashfocus_guard.py` 正在运行于 `7742` 端口（即便离线，YouTube Shorts 仍默认保持屏蔽）。

---

## 许可证

MIT 协议 — 详见 [LICENSE](LICENSE)。
