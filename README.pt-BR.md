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

**Gatekeeper de dopamina sob Regra do Zero-Crédito para devs com TDAH: trava de processos Win32 + bloqueador 24/7 de YouTube Shorts (MV3) + hook para CLIs de IA + painel PWA com heatmap estilo GitHub.**

Bloqueadores comuns falham com devs TDAH/AuDHD porque você desliga em um clique impulsivo — ou negocia consigo mesmo dando crédito por *intenção* em vez de *execução*. O **slashfocus** aplica a **Regra do Zero-Crédito**: jogos e distrações ficam travados todo dia até você registrar **3 provas concretas** (`body`, `space`, `craft`), com cooldown anti-impulso para editar regras e trava automática de sono.

![slashfocus preview](assets/preview.png)

---

## Por que o slashfocus funciona?

Força de vontade falha às 23h ou depois de um bug chato. Em vez de notificações irritantes, o **slashfocus** une uma trava Win32 de ~20 MB, uma extensão MV3 contra Shorts e um hook para agentes de IA usando a mesma fonte de verdade local.

| Dimensão | slashfocus | Bloqueadores Comerciais Comuns |
| :--- | :--- | :--- |
| **Modelo de Destrava** | **Zero-Crédito (`3/3` provas reais diárias)** | Apenas timer ou confiança |
| **Trava de Processos** | Python stdlib `ctypes` na bandeja (~20 MB RAM) | App Electron pesado (250–500 MB RAM) |
| **YouTube Shorts** | Extensão Manifest V3 24/7 sincronizada via `:7742` | Bloqueia o YouTube inteiro ou fácil de burlar |
| **Hook para Agentes IA** | `SessionStart` / `UserPromptSubmit` impede side-quests travado | Nenhum |
| **Fricção Anti-Impulso** | Cooldown obrigatório + bypass auditado (`>=20` chars) | Desativa em 1 clique |
| **Custo & Privacidade** | **100% Gratuito, MIT, Local** | Assinatura paga + conta em nuvem |

---

## Arquitetura

```mermaid
flowchart LR
    C["config.json\nProofs · Processes · Domains · Sleep Window"] --> Core["slashfocus_core.py\nZero-Credit State Engine"]
    Core --> Guard["slashfocus_guard.py\nWin32 Tray · Process Guard · HTTP API :7742"]
    Guard --> PWA["PWA Cockpit\nHeatmap · Pomodoro · Room Reset"]
    Guard -->|"GET /api/ext-rules"| Ext["Chromium MV3 Extension\n24/7 YouTube Shorts Blocker"]
    Core --> Hook["hooks/ai_agent_gatekeeper.py\nAI Coding CLI Gatekeeper Hook"]
```

- **`slashfocus_core.py`** — Motor de estado das 3 provas diárias, modos (`LOCKED`, `UNLOCKED`, `POMODORO`, `SLEEP_LOCK`), streaks e bypasses auditados.
- **`slashfocus_guard.py`** — Ícone nativo Win32 + vigia de processos + servidor HTTP local (`http://127.0.0.1:7742`) do dashboard PWA e `/api/ext-rules`.
- **`extensions/youtube-shorts-blocker/`** — Extensão Manifest V3 leve que remove Shorts e sincroniza domínios bloqueados em tempo real.
- **`hooks/ai_agent_gatekeeper.py`** — Injeta seu estado real nos CLIs de IA para que o agente não alimente procrastinação enquanto `LOCKED`.

---

## Comandos CLI e Modos

| Comando | Descrição |
| :--- | :--- |
| `python slashfocus_guard.py` | Sobe o ícone da bandeja + trava de processos + painel PWA (`http://127.0.0.1:7742`) |
| `python slashfocus_core.py status` | Mostra modo atual (`LOCKED` / `UNLOCKED` / `SLEEP_LOCK`), provas do dia e streak |
| `python slashfocus_core.py done <chave> "<prova>"` | Registra prova concreta executada (`body`, `space` ou `craft`) |
| `python slashfocus_core.py bypass "<motivo>" 30` | Libera bypass auditado de 30 min (exige motivo explícito >= 20 caracteres) |
| `python slashfocus_core.py pomodoro 25 "<tarefa>"` | Inicia bloco Pomodoro estrito de 25 minutos |

---

## Início Rápido

```powershell
git clone https://github.com/scarabelotdev/slashfocus.git
cd slashfocus
pip install -r requirements.txt
copy config.example.json config.json
python slashfocus_guard.py
```

### Carregar Extensão no Navegador (Chrome / Edge / Brave / Thorium)
1. Abra `chrome://extensions` e ative o **Modo do desenvolvedor**.
2. Clique em **Carregar sem compactação** e selecione `extensions/youtube-shorts-blocker`.

---

## Configuração (`config.json`)

Personalize seu `config.json`:
- **`proofs`**: Defina suas 3 entregas diárias inegociáveis.
- **`blocked_processes`**: Liste executáveis bloqueados em `LOCKED`, `POMODORO` ou `SLEEP_LOCK`.
- **`sleep_window`**: Janela noturna automática de sono (ex: `22:30`–`05:30`).
- **`anti_impulse_seconds`**: Tempo de espera obrigatório para afrouxar regras.

---

## Solução de Problemas

- **Extensão marca offline:** Confirme que `slashfocus_guard.py` está ativo na porta `7742`. Mesmo offline, o YouTube Shorts continua bloqueado 24/7.
- **Processo elevado não fecha:** Launchers rodando como Administrador exigem rodar `slashfocus_guard.py` no mesmo nível.

---

## Licença

Licença MIT — veja [LICENSE](LICENSE).
