<p align="right">
  <a href="./README.md"><img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> EN</a>
  &nbsp;·&nbsp;
  <img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> <strong>PT-BR</strong>
  &nbsp;·&nbsp;
  <a href="./README.ja.md"><img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> 日本語</a>
  &nbsp;·&nbsp;
  <a href="./README.zh-CN.md"><img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> 中文</a>
</p>

# slashfocus

> **Trava de dopamina sob Regra do Zero-Crédito para devs com TDAH/AuDHD: bloqueador Ring-0 de processos no Windows + extensão MV3 anti-YouTube Shorts 24/7 + hook para CLIs de IA + PWA de streak estilo GitHub.**

![SlashFocus Dashboard](assets/preview.png)

Bloqueadores comuns falham porque basta um clique impulsivo para desligá-los — ou negociar "recompensa por intenção". O **`slashfocus`** aplica a **Regra do Zero-Crédito**: jogos e distrações de alta dopamina ficam travados todo dia até você registrar **3 provas concretas** (`body`, `space`, `craft`), com cooldown anti-impulso para alterar regras e bloqueio automático no horário de sono.

---

## Arquitetura

```mermaid
flowchart LR
    C[config.json
Provas · Processos · Domínios · Sono] --> Core[slashfocus_core.py
Motor Zero-Crédito]
    Core --> Guard[slashfocus_guard.py
Tray Win32 · Trava · API :7742]
    Guard --> PWA[PWA Cockpit
Heatmap · Pomodoro · Reset]
    Guard -->|GET /api/ext-rules| Ext[Extensão Chromium MV3
Bloqueador 24/7 de Shorts]
    Core --> Hook[hooks/ai_agent_gatekeeper.py
Hook para CLIs de IA]
```

---

## Recursos Principais

- **Regra do Zero-Crédito (`3/3` Provas):** Defina suas 3 provas diárias inegociáveis em [`config.example.json`](config.example.json). Enquanto faltar qualquer prova, o sistema permanece em `LOCKED`.
- **Trava Nativa Win32 + System Tray (~20 MB RAM):** Ícone de bandeja em `ctypes` puro (`slashfocus_guard.py`) aplicando regras `LOCKED`, `POMODORO`, `SLEEP` e `ALWAYS` — zero Electron.
- **Bloqueador 24/7 de YouTube Shorts ([`extensions/youtube-shorts-blocker`](extensions/youtube-shorts-blocker)):** Extensão Manifest V3 minimalista sincronizada ao vivo com `http://127.0.0.1:7742/api/ext-rules`.
- **Hook de CLI de IA ([`hooks/ai_agent_gatekeeper.py`](hooks/ai_agent_gatekeeper.py)):** Injeta seu estado real de trava nos agentes de código para evitar procrastinação produtiva enquanto estiver `LOCKED`.
- **Fricção Anti-Impulso:** Desativar regras exige contagem regressiva obrigatória, e bypass temporário exige justificativa auditada (`>= 20` caracteres).

---

## Início Rápido

```powershell
git clone https://github.com/scarabelotdev/slashfocus.git
cd slashfocus
pip install -r requirements.txt
copy config.example.json config.json
python slashfocus_guard.py
```

Via CLI:
```powershell
python slashfocus_core.py status
python slashfocus_core.py done body "20 flexoes + caminhada de 15m"
python slashfocus_core.py bypass "Deploy emergencial de hotfix em producao" 30
```

## Licença

[MIT](LICENSE)
