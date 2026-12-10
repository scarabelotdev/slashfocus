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

> **面向 ADHD 开发者的零信用专注门禁：Windows Ring-0 进程锁 + 24/7 YouTube Shorts MV3 屏蔽扩展 + AI CLI 门禁钩子 + GitHub 风格热力图 PWA。**

![SlashFocus Dashboard](assets/preview.png)

传统专注工具容易在冲动下被一键关闭。**`slashfocus`** 执行 **零信用原则**：每天必须提交 **3 项真实行动证明**（`body`、`space`、`craft`）才能解锁高多巴胺应用，同时内置防冲动倒计时与夜间睡眠锁。

---

## 核心特性

- **每日 3/3 实证解锁：** 在 [`config.example.json`](config.example.json) 中自定义 3 项每日必做清单，未完成前保持 `LOCKED`。
- **原生 Win32 托盘与进程锁（~20 MB 内存）：** 纯 Python 标准库 `ctypes` 托盘守护进程（`slashfocus_guard.py`），零 Electron 开销。
- **24/7 YouTube Shorts 屏蔽扩展（[`extensions/youtube-shorts-blocker`](extensions/youtube-shorts-blocker)）：** 极简 Manifest V3 扩展，实时同步本地 `:7742/api/ext-rules`。
- **AI 编程 CLI 钩子（[`hooks/ai_agent_gatekeeper.py`](hooks/ai_agent_gatekeeper.py)）：** 将真实锁定状态注入 AI 命令行助手，阻止在锁定期间开新坑。
- **防冲动摩擦机制：** 修改规则需等待冷却倒计时，临时放行必须填写不少于 20 字的审计原因。

---

## 快速开始

```powershell
git clone https://github.com/scarabelotdev/slashfocus.git
cd slashfocus
pip install -r requirements.txt
copy config.example.json config.json
python slashfocus_guard.py
```

## 开源协议

[MIT](LICENSE)
