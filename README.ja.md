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

> **ADHD 開発者のためのゼロクレジット集中ゲートキーパー：Windows Ring-0 プロセスロック + 24 時間 YouTube ショート遮断 MV3 拡張 + AI CLI フック + GitHub 風ストリーク PWA。**

![SlashFocus Dashboard](assets/preview.png)

通常の集中アプリは衝動的なワンクリックで無効化できてしまいます。**`slashfocus`** は **ゼロクレジット原則** を徹底し、毎日の **3 つの具体的実績**（`body` / `space` / `craft`）を記録するまでゲームや高ドーパミン要因をロックし続けます。

---

## 主な機能

- **3/3 実績アンロック:** [`config.example.json`](config.example.json) で毎日の必須項目を定義。達成前は常に `LOCKED`。
- **純粋 Win32 トレイ & プロセス監視（約 20 MB RAM）:** Electron 不使用、標準 `ctypes` による軽量常駐 (`slashfocus_guard.py`)。
- **YouTube ショート 24 時間遮断 ([`extensions/youtube-shorts-blocker`](extensions/youtube-shorts-blocker)):** ローカル API (`:7742/api/ext-rules`) と同期する軽量 MV3 拡張。
- **AI コーディング CLI フック ([`hooks/ai_agent_gatekeeper.py`](hooks/ai_agent_gatekeeper.py)):** ロック状態を AI エージェントへ通知し、寄り道開発を防止。
- **衝動防止クールダウン:** ルール解除には待機タイマー、一時バイパスには 20 文字以上の理由記録が必須。

---

## クイックスタート

```powershell
git clone https://github.com/scarabelotdev/slashfocus.git
cd slashfocus
pip install -r requirements.txt
copy config.example.json config.json
python slashfocus_guard.py
```

## ライセンス

[MIT](LICENSE)
