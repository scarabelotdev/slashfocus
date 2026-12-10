(() => {
  const $ = (id) => document.getElementById(id);

  const FALLBACK_STATE = {
    mode: 'LOCKED',
    unlocked: false,
    date: new Date().toISOString().slice(0, 10),
    done_count: 2,
    total_proofs: 3,
    streak: 9,
    focus_minutes_today: 75,
    shorts_blocked_total: 42,
    proof_keys: ['body', 'space', 'craft'],
    proof_defs: {
      body: { label: 'Body — Movement & Calisthenics', placeholder: 'What physical movement did you actually do?', chips: [['15 push-ups', '15 slow push-ups + stretch'], ['20m walk', '20-minute outdoor walk']] },
      space: { label: 'Space — Clear Desk or Room', placeholder: 'Which physical zone did you reset?', chips: [['Clean desk', 'Desk 100% cleared (15m)'], ['Room reset', 'Floor clear and bed made']] },
      craft: { label: 'Craft — 1 Focused 50-Min Work Block', placeholder: 'What concrete deliverable did you ship?', chips: [['50m Deep Work', '50m uninterrupted coding block'], ['Ship PR', 'Shipped scoped feature with tests']] }
    },
    proofs: {
      body: { note: '20 slow push-ups + 15m morning walk' },
      space: { note: 'Desk cleared, cables organized, trash bag out' }
    },
    rules: [
      { kind: 'process', pattern: 'steam.exe', mode: 'LOCKED', label: 'Process: steam.exe', hits: 3 },
      { kind: 'domain', pattern: 'youtube.com/shorts', mode: 'ALWAYS', label: 'YouTube Shorts (24/7)', hits: 42 },
      { kind: 'domain', pattern: 'reddit.com', mode: 'POMO_SLEEP', label: 'Reddit (Focus + Sleep)', hits: 7 }
    ],
    heatmap: Array.from({ length: 42 }, (_, i) => ({ level: [1, 2, 3, 4, 3, 2, 4][i % 7] })),
    quote: { text: 'Action comes first; motivation shows up ten minutes later.', author: 'Zero-Credit Rule' }
  };

  function render(st) {
    $('todayDate').textContent = st.date || '';
    const mp = $('modePill');
    mp.textContent = `${st.mode} · ${st.done_count}/${st.total_proofs} PROOFS`;
    mp.className = 'pill ' + (st.unlocked ? 'unlocked' : 'locked');
    $('streakPill').textContent = `STREAK: ${st.streak || 0} DAYS`;
    $('shortsPill').textContent = `SHORTS BLOCKED: ${st.shorts_blocked_total || 0}`;
    $('focusMins').textContent = `${st.focus_minutes_today || 0}m focused today`;

    const plist = $('proofList');
    plist.innerHTML = (st.proof_keys || ['body', 'space', 'craft']).map((k) => {
      const def = (st.proof_defs || {})[k] || { label: k, chips: [] };
      const logged = (st.proofs || {})[k];
      const chips = (def.chips || []).map(([lbl, val]) =>
        `<span class="chip" onclick="fillProof('${k}', '${String(val).replace(/'/g, '')}')">${lbl}</span>`
      ).join('');
      return `
        <div class="proof ${logged ? 'done' : ''}">
          <div class="proof-head">
            <strong>${def.label || k}</strong>
            <span class="mono">${logged ? 'VERIFIED ✓' : 'PENDING'}</span>
          </div>
          ${logged
            ? `<div class="mono" style="color:var(--mint)">${logged.note}</div>`
            : `<div class="chips">${chips}</div>
               <div class="row">
                 <input type="text" id="in_${k}" placeholder="${def.placeholder || 'Describe concrete proof...'}" />
                 <button class="primary" onclick="submitProof('${k}')">Log Proof</button>
               </div>`}
        </div>`;
    }).join('');

    const hm = $('heatmapGrid');
    const cells = (st.heatmap || []).slice(-42);
    hm.innerHTML = cells.map((c) => `<div class="cell l${c.level || 0}" title="${c.date || ''}"></div>`).join('');

    const rl = $('rulesList');
    rl.innerHTML = (st.rules || []).slice(0, 6).map((r) => `
      <div class="rule">
        <span>${r.label || r.pattern}</span>
        <span class="mono">${r.mode} · ${r.hits || 0} hits</span>
      </div>`).join('');

    if (st.quote && st.quote.text) {
      $('quoteBox').textContent = `"${st.quote.text}" — ${st.quote.author || 'SlashFocus'}`;
    }
  }

  async function refresh() {
    try {
      const res = await fetch('/api/state');
      if (!res.ok) throw new Error('offline');
      render(await res.json());
    } catch (_) {
      render(FALLBACK_STATE);
    }
  }

  window.fillProof = (k, val) => {
    const el = $('in_' + k);
    if (el) el.value = val;
  };

  window.submitProof = async (k) => {
    const el = $('in_' + k);
    if (!el || !el.value.trim()) return;
    await fetch('/api/complete', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key: k, note: el.value.trim() })
    });
    await refresh();
  };

  window.startPomo = async (mins) => {
    $('timerDisplay').textContent = `${mins}:00`;
    await fetch('/api/pomo/start', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ task: `${mins}m Focus Sprint`, minutes: mins, shield: true })
    });
    await refresh();
  };

  window.stopPomo = async (completed) => {
    await fetch('/api/pomo/stop', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ completed })
    });
    await refresh();
  };

  refresh();
})();
