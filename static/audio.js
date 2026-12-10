/* SlashFocus — Multi-Layer Procedural Cozy Audio Engine (100% Offline WebAudio + Lofi Radio + Singing Bowl Breath Cues) */
(() => {
  let audioCtx = null;
  let noiseMaster = null;
  let masterVol = 55;
  let radioPlaying = false;

  const LAYER_META = {
    rain:    { label: "Rain",      defVol: 55 },
    fire:    { label: "Fireplace", defVol: 50 },
    brown:   { label: "Brown",     defVol: 50 },
    wind:    { label: "Wind",      defVol: 40 },
    thunder: { label: "Thunder",   defVol: 45 },
    drone:   { label: "Drone",     defVol: 35 },
  };

  const PRESETS = {
    cabin:  { label: "Rain + Fireplace", layers: { rain: 55, fire: 52 } },
    cosmos: { label: "Night Cosmos",     layers: { wind: 42, drone: 32 } },
    audhd:  { label: "AuDHD Focus",      layers: { brown: 55, rain: 28 } },
    storm:  { label: "Cabin Storm",      layers: { rain: 62, fire: 42, thunder: 48 } },
  };

  // activeLayers[kind] = { nodes: [], gain: GainNode, timer?: id }
  const activeLayers = {};
  const layerVols = { rain: 55, fire: 50, brown: 50, wind: 40, thunder: 45, drone: 35 };

  function getRadioEl() {
    return document.getElementById("lofi-audio");
  }

  function ensureAudioCtx() {
    if (!audioCtx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      audioCtx = new AC();
      noiseMaster = audioCtx.createGain();
      noiseMaster.gain.value = (masterVol / 100) * 0.55;
      noiseMaster.connect(audioCtx.destination);
    }
    return audioCtx;
  }

  function playBreathCue(phase) {
    try {
      const ctx = ensureAudioCtx();
      if (ctx.state === "suspended") ctx.resume();
      const now = ctx.currentTime;
      const presets = {
        inhale:  { freqs: [261.63, 392.0],  dur: 1.5, peak: 0.042 },
        inhale2: { freqs: [329.63, 493.88], dur: 0.9, peak: 0.036 },
        hold:    { freqs: [329.63],         dur: 1.1, peak: 0.028 },
        exhale:  { freqs: [220.0, 329.63],  dur: 2.0, peak: 0.042 },
        rest:    { freqs: [196.0],          dur: 1.3, peak: 0.025 },
      };
      const p = presets[phase] || presets.inhale;
      p.freqs.forEach((freq, i) => {
        const osc = ctx.createOscillator();
        const g = ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(freq, now);
        const start = now + i * 0.06;
        const amp = p.peak * (i === 0 ? 1 : 0.45);
        g.gain.setValueAtTime(0.0001, start);
        g.gain.linearRampToValueAtTime(amp, start + 0.09);
        g.gain.exponentialRampToValueAtTime(0.0001, start + p.dur);
        osc.connect(g).connect(ctx.destination);
        osc.start(start);
        osc.stop(start + p.dur + 0.05);
      });
    } catch {}
  }

  function playBreathComplete() {
    try {
      const ctx = ensureAudioCtx();
      if (ctx.state === "suspended") ctx.resume();
      const now = ctx.currentTime;
      [261.63, 329.63, 392.0, 523.25].forEach((freq, i) => {
        const osc = ctx.createOscillator(), g = ctx.createGain();
        osc.type = "sine";
        osc.frequency.value = freq;
        const t = now + i * 0.16;
        g.gain.setValueAtTime(0.0001, t);
        g.gain.linearRampToValueAtTime(0.055, t + 0.05);
        g.gain.exponentialRampToValueAtTime(0.0001, t + 1.8);
        osc.connect(g).connect(ctx.destination);
        osc.start(t);
        osc.stop(t + 1.85);
      });
    } catch {}
  }

  function playDopaminePop(combo = 1) {
    try {
      const ctx = ensureAudioCtx();
      if (ctx.state === "suspended") ctx.resume();
      const scale = [392.0, 440.0, 493.88, 587.33, 659.25, 783.99, 880.0, 987.77];
      const base = scale[(Math.max(1, combo) - 1) % scale.length];
      const now = ctx.currentTime;
      [base, base * 1.5].forEach((freq, i) => {
        const osc = ctx.createOscillator(), g = ctx.createGain();
        osc.type = i === 0 ? "triangle" : "sine";
        osc.frequency.setValueAtTime(freq, now + i * 0.055);
        g.gain.setValueAtTime(0.001, now + i * 0.055);
        g.gain.linearRampToValueAtTime(i === 0 ? 0.11 : 0.07, now + i * 0.055 + 0.015);
        g.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.055 + 0.34);
        osc.connect(g).connect(ctx.destination);
        osc.start(now + i * 0.055);
        osc.stop(now + i * 0.055 + 0.36);
      });
    } catch {}
  }

  function playZoneClear() {
    try {
      const ctx = ensureAudioCtx();
      if (ctx.state === "suspended") ctx.resume();
      const now = ctx.currentTime;
      [392.0, 493.88, 587.33, 783.99].forEach((freq, i) => {
        const osc = ctx.createOscillator(), g = ctx.createGain();
        osc.type = "triangle";
        osc.frequency.value = freq;
        const t = now + i * 0.09;
        g.gain.setValueAtTime(0.001, t);
        g.gain.linearRampToValueAtTime(0.095, t + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, t + 0.85);
        osc.connect(g).connect(ctx.destination);
        osc.start(t);
        osc.stop(t + 0.9);
      });
    } catch {}
  }

  function playChime() {
    try {
      const ctx = ensureAudioCtx();
      if (ctx.state === "suspended") ctx.resume();
      [523.25, 659.25, 783.99].forEach((freq, i) => {
        const osc = ctx.createOscillator(), g = ctx.createGain();
        osc.type = "sine";
        osc.frequency.value = freq;
        g.gain.setValueAtTime(0.001, ctx.currentTime + i * 0.13);
        g.gain.exponentialRampToValueAtTime(0.09, ctx.currentTime + i * 0.13 + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + i * 0.13 + 0.5);
        osc.connect(g).connect(ctx.destination);
        osc.start(ctx.currentTime + i * 0.13);
        osc.stop(ctx.currentTime + i * 0.13 + 0.52);
      });
    } catch {}
  }

  function buildSeamlessNoiseBuffer(ctx, kind) {
    const sr = ctx.sampleRate;
    const len = sr * 6;
    const buf = ctx.createBuffer(2, len, sr);
    for (let ch = 0; ch < 2; ch++) {
      const out = buf.getChannelData(ch);
      if (kind === "brown") {
        let last = 0;
        for (let i = 0; i < len; i++) {
          const w = Math.random() * 2 - 1;
          last = (last + 0.025 * w) / 1.025;
          out[i] = Math.max(-1, Math.min(1, last * 3.8));
        }
      } else if (kind === "crackle") {
        let env = 0;
        for (let i = 0; i < len; i++) {
          if (Math.random() < 0.00045) env = 0.45 + Math.random() * 0.55;
          out[i] = (Math.random() * 2 - 1) * env;
          env *= 0.993;
        }
      } else {
        let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
        for (let i = 0; i < len; i++) {
          const w = Math.random() * 2 - 1;
          b0 = 0.99886 * b0 + w * 0.0555179;
          b1 = 0.99332 * b1 + w * 0.0750759;
          b2 = 0.96900 * b2 + w * 0.1538520;
          b3 = 0.86650 * b3 + w * 0.3104856;
          b4 = 0.55000 * b4 + w * 0.5329522;
          b5 = -0.7616 * b5 - w * 0.0168980;
          out[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.075;
          b6 = w * 0.115926;
        }
      }
      const fade = Math.floor(sr * 0.15);
      for (let i = 0; i < fade; i++) {
        const t = i / fade;
        out[len - fade + i] = out[len - fade + i] * (1 - t) + out[i] * t;
      }
    }
    return buf;
  }

  function syncAudioUI() {
    const activeKeys = Object.keys(activeLayers);
    const names = activeKeys.map((k) => LAYER_META[k]?.label || k);

    Object.keys(LAYER_META).forEach((k) => {
      const isOn = Boolean(activeLayers[k]);
      document.querySelectorAll(`[data-sound-layer="${k}"]`).forEach((btn) => btn.classList.toggle("active", isOn));
      const row = document.getElementById("mix-row-" + k);
      if (row) row.classList.toggle("on", isOn);
      const sl = document.getElementById("mix-vol-" + k);
      if (sl) sl.value = String(layerVols[k] ?? 50);
    });

    ["noise-vol", "refuge-noise-vol"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.value = String(masterVol);
    });
    const volLbl = document.getElementById("noise-vol-lbl");
    if (volLbl) volLbl.textContent = masterVol + "%";
    const refVolLbl = document.getElementById("refuge-noise-vol-lbl");
    if (refVolLbl) refVolLbl.textContent = masterVol + "%";

    const rainBtn = document.getElementById("breath-rain-btn");
    if (rainBtn) {
      const rainOn = Boolean(activeLayers.rain);
      rainBtn.classList.toggle("active", rainOn);
      rainBtn.textContent = rainOn ? "Rain: ON" : "Rain";
    }

    const st = document.getElementById("noise-status");
    if (st) st.textContent = names.length ? names.join(" + ") : "Off";
    const hBadge = document.getElementById("today-sound-badge");
    if (hBadge) hBadge.textContent = names.length ? names.join(" + ") : "Audio off";

    const mini = document.getElementById("mini-audio-lbl");
    const miniBtn = document.getElementById("mini-lofi-btn");
    if (miniBtn) miniBtn.textContent = radioPlaying ? "Pause Lofi" : "Lofi";
    if (mini) {
      const parts = [...names];
      if (radioPlaying) parts.push("Lofi");
      mini.textContent = parts.length ? parts.join(" + ") : "Audio off";
    }
  }

  function stopLayer(kind) {
    const entry = activeLayers[kind];
    if (!entry) return;
    if (entry.timer) clearTimeout(entry.timer);
    entry.nodes.forEach((n) => {
      try { if (typeof n.stop === "function") n.stop(); } catch {}
      try { n.disconnect(); } catch {}
    });
    try { entry.gain.disconnect(); } catch {}
    delete activeLayers[kind];
    syncAudioUI();
  }

  function stopNoise() {
    Object.keys(activeLayers).forEach((k) => stopLayer(k));
    syncAudioUI();
  }

  async function startLayer(kind, customVol) {
    if (!LAYER_META[kind]) return;
    if (typeof customVol === "number") {
      layerVols[kind] = Math.max(0, Math.min(100, customVol));
    }
    if (activeLayers[kind]) {
      setLayerVol(kind, layerVols[kind]);
      return;
    }
    try {
      const ctx = ensureAudioCtx();
      await ctx.resume();
      const layerGain = ctx.createGain();
      const v = (layerVols[kind] ?? LAYER_META[kind].defVol) / 100;
      layerGain.gain.setValueAtTime(0.001, ctx.currentTime);
      layerGain.gain.linearRampToValueAtTime(v, ctx.currentTime + 0.35);
      layerGain.connect(noiseMaster);

      const nodes = [];
      let timer = null;

      if (kind === "brown") {
        const src = ctx.createBufferSource();
        src.buffer = buildSeamlessNoiseBuffer(ctx, "brown");
        src.loop = true;
        const lp = ctx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 320;
        src.connect(lp).connect(layerGain);
        src.start();
        nodes.push(src, lp);
      } else if (kind === "rain") {
        const src = ctx.createBufferSource();
        src.buffer = buildSeamlessNoiseBuffer(ctx, "pink");
        src.loop = true;
        const lp = ctx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 1750;
        const hp = ctx.createBiquadFilter(); hp.type = "highpass"; hp.frequency.value = 190;
        const lfo = ctx.createOscillator(), lg = ctx.createGain(), mg = ctx.createGain();
        lfo.frequency.value = 0.13; lg.gain.value = 0.12; mg.gain.value = 0.88;
        lfo.connect(lg).connect(mg.gain);
        src.connect(hp).connect(lp).connect(mg).connect(layerGain);
        src.start(); lfo.start();
        nodes.push(src, hp, lp, lfo, lg, mg);
      } else if (kind === "fire") {
        const rumble = ctx.createBufferSource();
        rumble.buffer = buildSeamlessNoiseBuffer(ctx, "brown");
        rumble.loop = true;
        const rlp = ctx.createBiquadFilter(); rlp.type = "lowpass"; rlp.frequency.value = 210;
        const rg = ctx.createGain(); rg.gain.value = 0.65;
        rumble.connect(rlp).connect(rg).connect(layerGain);
        rumble.start();

        const crack = ctx.createBufferSource();
        crack.buffer = buildSeamlessNoiseBuffer(ctx, "crackle");
        crack.loop = true;
        const cbp = ctx.createBiquadFilter(); cbp.type = "bandpass"; cbp.frequency.value = 2200; cbp.Q.value = 1.2;
        const cg = ctx.createGain(); cg.gain.value = 0.72;
        crack.connect(cbp).connect(cg).connect(layerGain);
        crack.start();
        nodes.push(rumble, rlp, rg, crack, cbp, cg);
      } else if (kind === "wind") {
        const src = ctx.createBufferSource();
        src.buffer = buildSeamlessNoiseBuffer(ctx, "pink");
        src.loop = true;
        const bp = ctx.createBiquadFilter(); bp.type = "bandpass"; bp.frequency.value = 380; bp.Q.value = 2.4;
        const lfo = ctx.createOscillator(), lg = ctx.createGain();
        lfo.frequency.value = 0.085; lg.gain.value = 175;
        lfo.connect(lg).connect(bp.frequency);
        const wg = ctx.createGain(); wg.gain.value = 1.05;
        src.connect(bp).connect(wg).connect(layerGain);
        src.start(); lfo.start();
        nodes.push(src, bp, lfo, lg, wg);
      } else if (kind === "thunder") {
        const src = ctx.createBufferSource();
        src.buffer = buildSeamlessNoiseBuffer(ctx, "brown");
        src.loop = true;
        const lp = ctx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 115;
        const tg = ctx.createGain(); tg.gain.value = 0.02;
        src.connect(lp).connect(tg).connect(layerGain);
        src.start();
        nodes.push(src, lp, tg);

        const scheduleRumble = (initialDelay) => {
          timer = setTimeout(() => {
            if (!activeLayers.thunder) return;
            const now = ctx.currentTime;
            const peak = 0.75 + Math.random() * 0.45;
            tg.gain.cancelScheduledValues(now);
            tg.gain.setValueAtTime(0.02, now);
            tg.gain.linearRampToValueAtTime(peak, now + 0.9);
            tg.gain.exponentialRampToValueAtTime(peak * 0.45, now + 2.4);
            tg.gain.exponentialRampToValueAtTime(0.02, now + 5.8);
            scheduleRumble(13000 + Math.random() * 14000);
          }, initialDelay);
          if (activeLayers.thunder) activeLayers.thunder.timer = timer;
        };
        scheduleRumble(1800);
      } else if (kind === "drone") {
        const lp = ctx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 320;
        lp.connect(layerGain);
        [144, 144.6, 216].forEach((freq, idx) => {
          const osc = ctx.createOscillator(), g = ctx.createGain();
          osc.type = idx === 2 ? "triangle" : "sine";
          osc.frequency.value = freq; g.gain.value = idx === 2 ? 0.07 : 0.15;
          osc.connect(g).connect(lp); osc.start();
          nodes.push(osc, g);
        });
        nodes.push(lp);
      }

      activeLayers[kind] = { nodes, gain: layerGain, timer };
      syncAudioUI();
    } catch {
      const st = document.getElementById("noise-status");
      if (st) st.textContent = "Audio error";
    }
  }

  async function toggleNoise(kind) {
    if (activeLayers[kind]) {
      stopLayer(kind);
    } else {
      await startLayer(kind);
    }
  }

  function setLayerVol(kind, val) {
    const num = Math.max(0, Math.min(100, Number(val) || 0));
    layerVols[kind] = num;
    if (activeLayers[kind] && audioCtx) {
      activeLayers[kind].gain.gain.setTargetAtTime(num / 100, audioCtx.currentTime, 0.05);
    } else if (num > 0) {
      startLayer(kind, num);
    }
  }

  async function applyPreset(key) {
    const p = PRESETS[key];
    if (!p) return;
    stopNoise();
    for (const [layerKey, vol] of Object.entries(p.layers)) {
      await startLayer(layerKey, vol);
    }
    syncAudioUI();
  }

  function setNoiseVol(v) {
    masterVol = Math.max(0, Math.min(100, Number(v) || 0));
    if (noiseMaster && audioCtx) {
      noiseMaster.gain.setTargetAtTime((masterVol / 100) * 0.55, audioCtx.currentTime, 0.04);
    }
    syncAudioUI();
  }

  function startRadioStream(url) {
    const el = getRadioEl();
    if (!el) return;
    const st = document.getElementById("radio-status");
    if (st) st.textContent = "Connecting...";
    el.src = url;
    el.load();
    el.play().then(() => {
      radioPlaying = true;
      syncAudioUI();
    }).catch(() => {
      radioPlaying = false;
      if (st) st.textContent = "Stopped";
      const btn = document.getElementById("radio-toggle");
      if (btn) btn.textContent = "Play";
      syncAudioUI();
    });
  }

  function toggleRadio() {
    const el = getRadioEl();
    if (!el) return;
    if (radioPlaying && !el.paused) {
      el.pause(); el.removeAttribute("src"); el.load();
      radioPlaying = false;
      const st = document.getElementById("radio-status");
      if (st) st.textContent = "Stopped";
      const btn = document.getElementById("radio-toggle");
      if (btn) btn.textContent = "Play";
      syncAudioUI();
      return;
    }
    const sel = document.getElementById("radio-select");
    startRadioStream(sel ? sel.value : "https://listen.reyfm.de/lofi_192kbps.mp3");
  }

  function switchRadioIfPlaying() {
    if (radioPlaying) {
      const sel = document.getElementById("radio-select");
      if (sel) startRadioStream(sel.value);
    }
  }

  function setRadioVol(v) {
    const lbl = document.getElementById("radio-vol-lbl");
    if (lbl) lbl.textContent = v + "%";
    const el = getRadioEl();
    if (el) el.volume = Number(v) / 100;
  }

  function initRadioListeners() {
    const el = getRadioEl();
    if (!el) return;
    el.volume = 0.4;
    el.addEventListener("playing", () => {
      radioPlaying = true;
      const st = document.getElementById("radio-status");
      if (st) st.textContent = "Live";
      const btn = document.getElementById("radio-toggle");
      if (btn) btn.textContent = "Pause";
      syncAudioUI();
    });
    el.addEventListener("waiting", () => {
      const st = document.getElementById("radio-status");
      if (st) st.textContent = "Connecting...";
    });
    el.addEventListener("error", () => {
      if (!radioPlaying) return;
      const sel = document.getElementById("radio-select");
      if (sel) {
        sel.selectedIndex = (sel.selectedIndex + 1) % sel.options.length;
        startRadioStream(sel.value);
      }
    });
    syncAudioUI();
  }

  window.SlashFocusAudio = {
    init: initRadioListeners,
    playChime,
    playDopaminePop,
    playZoneClear,
    playBreathCue,
    playBreathComplete,
    toggleNoise,
    startLayer,
    stopLayer,
    setLayerVol,
    applyPreset,
    stopNoise,
    setNoiseVol,
    toggleRadio,
    switchRadioIfPlaying,
    setRadioVol,
    getActiveNoise: () => Object.keys(activeLayers)[0] || null,
    getActiveLayers: () => Object.keys(activeLayers),
    isLayerActive: (k) => Boolean(activeLayers[k]),
  };
})();
