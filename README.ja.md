<p align="right">
  <a href="./README.md"><img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> EN</a>
  &nbsp;·&nbsp;
  <a href="./README.pt-BR.md"><img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> PT-BR</a>
  &nbsp;·&nbsp;
  <img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> <strong>日本語</strong>
  &nbsp;·&nbsp;
  <a href="./README.zh-CN.md"><img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> 中文</a>
</p>

# slashfocus

**ADHD 開発者のためのゼロクレジット集中ゲートキーパー：Win32 プロセスロック＋24/7 YouTube ショート遮断 MV3 拡張＋AI CLI フック＋GitHub 風ストリーク PWA。**

従来の集中アプリは衝動的な 1 クリックで解除できてしまいます。**slashfocus** は「意図ではなく実行のみを認める」**ゼロクレジット原則**を採用し、毎日の 3 つの具体的行動（`body`・`space`・`craft`）を完了するまで娯楽アプリとショート動画をロックします。

![slashfocus preview](assets/preview.png)

---

## なぜ slashfocus なのか

深夜やバグ対応直後の意志力に頼らず、約 20 MB の Win32 デーモン・ブラウザ拡張・AI CLI フックが同一のローカル状態を共有して衝動的な脱線を防ぎます。

| 比較項目 | slashfocus | 一般的な集中アプリ |
| :--- | :--- | :--- |
| **解除条件** | **毎日 3/3 の実行証明（Zero-Credit）** | タイマーのみ / 自己申告 |
| **プロセス監視** | 純 Python `ctypes` Win32 常駐（約 20 MB） | 重い Electron（250〜500 MB） |
| **YouTube ショート** | MV3 拡張が `:7742` と同期し 24 時間遮断 | サイト全体ブロック |
| **AI エージェント連携** | `SessionStart` フックで脱線開発を防止 | なし |
| **コスト** | **完全無料・MIT・ローカル完結** | 有料サブスク |

---

## アーキテクチャ

```mermaid
flowchart LR
    C["config.json\nProofs · Processes · Domains · Sleep Window"] --> Core["slashfocus_core.py\nZero-Credit State Engine"]
    Core --> Guard["slashfocus_guard.py\nWin32 Tray · Process Guard · HTTP API :7742"]
    Guard --> PWA["PWA Cockpit\nHeatmap · Pomodoro · Room Reset"]
    Guard -->|"GET /api/ext-rules"| Ext["Chromium MV3 Extension\n24/7 YouTube Shorts Blocker"]
    Core --> Hook["hooks/ai_agent_gatekeeper.py\nAI Coding CLI Gatekeeper Hook"]
```

- **`slashfocus_core.py`** — 実行証明・ロック状態・ストリーク・監査バイパスを管理。
- **`slashfocus_guard.py`** — Win32 トレイ常駐＋プロセス監視＋ローカル PWA サーバー（`:7742`）。
- **`extensions/youtube-shorts-blocker/`** — ショート非表示＆ドメイン同期 MV3 拡張。
- **`hooks/ai_agent_gatekeeper.py`** — ロック状態を AI CLI へ注入するゲートフック。

---

## CLI コマンド

| コマンド | 機能 |
| :--- | :--- |
| `python slashfocus_guard.py` | トレイ・監視・PWA ダッシュボード起動 |
| `python slashfocus_core.py status` | 現在のロック状態と達成状況を表示 |
| `python slashfocus_core.py done <key> "<proof>"` | 実行証明を記録 |
| `python slashfocus_core.py bypass "<reason>" 30` | 20 文字以上の理由付き 30 分バイパス |
| `python slashfocus_core.py pomodoro 25 "<task>"` | 25 分ポモドーロロック開始 |

---

## クイックスタート

```powershell
git clone https://github.com/scarabelotdev/slashfocus.git
cd slashfocus
pip install -r requirements.txt
copy config.example.json config.json
python slashfocus_guard.py
```

---

## 設定（`config.json`）

`config.json` で 3 つの日次項目（`proofs`）、ロック対象プロセス（`blocked_processes`）、睡眠ロック時間帯（`sleep_window`）、衝動防止クールダウン（`anti_impulse_seconds`）を自由に調整できます。

---

## トラブルシューティング

- **拡張機能がオフライン表示:** `slashfocus_guard.py` が `:7742` で稼働中か確認してください（オフライン時もショート遮断は維持されます）。

---

## ライセンス

MIT License — 詳細は [LICENSE](LICENSE) を参照してください。
