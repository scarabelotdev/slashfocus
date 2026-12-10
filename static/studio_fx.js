/* SlashFocus — Ultralight Organic Studio Atmospheric Canvas (<1% CPU, auto-pauses when hidden) */
window.StudioFX = (() => {
  let fxMode = "rain";
  let isActiveFocus = false;
  let rafId = null;
  let particles = [];
  let t = 0;

  function initParticles(w, h, mode) {
    particles = [];
    if (mode === "rain") {
      for (let i = 0; i < 62; i++) {
        particles.push({
          x: Math.random() * w,
          y: Math.random() * h,
          len: 12 + Math.random() * 20,
          vy: 2.2 + Math.random() * 3.0,
          vx: -0.35 - Math.random() * 0.25,
          a: 0.12 + Math.random() * 0.22,
        });
      }
    } else if (mode === "embers") {
      for (let i = 0; i < 38; i++) {
        particles.push({
          x: Math.random() * w,
          y: Math.random() * h,
          r: 1.2 + Math.random() * 2.4,
          vy: -0.25 - Math.random() * 0.45,
          vx: (Math.random() - 0.5) * 0.35,
          phase: Math.random() * Math.PI * 2,
          a: 0.22 + Math.random() * 0.45,
        });
      }
    } else if (mode === "stars") {
      for (let i = 0; i < 68; i++) {
        particles.push({
          x: Math.random() * w,
          y: Math.random() * h * 0.85,
          r: 0.7 + Math.random() * 1.6,
          phase: Math.random() * Math.PI * 2,
          speed: 0.6 + Math.random() * 1.4,
          a: 0.20 + Math.random() * 0.55,
        });
      }
    }
  }

  function activeCanvas() {
    const zen = document.getElementById("zen-overlay");
    if (zen && zen.classList.contains("show")) return document.getElementById("zen-fx-canvas");
    const page = document.getElementById("page-focus");
    if (page && page.classList.contains("active")) return document.getElementById("studio-fx-canvas");
    return null;
  }

  function resizeCanvas(c) {
    const rect = c.getBoundingClientRect();
    const w = Math.max(300, Math.floor(rect.width));
    const h = Math.max(200, Math.floor(rect.height));
    if (c.width !== w || c.height !== h) {
      c.width = w;
      c.height = h;
      initParticles(w, h, fxMode);
    }
    return { w, h };
  }

  function frame() {
    rafId = null;
    if (fxMode === "off" || document.hidden) return;
    const c = activeCanvas();
    if (!c) return;
    const ctx = c.getContext("2d");
    if (!ctx) return;
    const { w, h } = resizeCanvas(c);
    if (!particles.length && (fxMode === "rain" || fxMode === "embers" || fxMode === "stars")) {
      initParticles(w, h, fxMode);
    }

    ctx.clearRect(0, 0, w, h);
    t += 0.015;

    if (fxMode === "rain") {
      ctx.lineWidth = 1.1;
      for (const p of particles) {
        ctx.strokeStyle = `rgba(210, 228, 220, ${p.a})`;
        ctx.beginPath();
        ctx.moveTo(p.x, p.y);
        ctx.lineTo(p.x + p.vx * 5, p.y + p.len);
        ctx.stroke();
        p.x += p.vx;
        p.y += p.vy;
        if (p.y > h + 20) { p.y = -20; p.x = Math.random() * (w + 60); }
        if (p.x < -20) p.x = w + 10;
      }
    } else if (fxMode === "embers") {
      for (const p of particles) {
        const flicker = 0.65 + 0.35 * Math.sin(t * 2.4 + p.phase);
        ctx.fillStyle = `rgba(232, 174, 96, ${(p.a * flicker).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
        p.x += p.vx + Math.sin(t + p.phase) * 0.18;
        p.y += p.vy;
        if (p.y < -12) { p.y = h + 12; p.x = Math.random() * w; }
      }
    } else if (fxMode === "stars") {
      for (const p of particles) {
        const tw = 0.45 + 0.55 * Math.sin(t * p.speed + p.phase);
        ctx.fillStyle = `rgba(246, 236, 214, ${(p.a * tw).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
      }
    } else if (fxMode === "pulse") {
      const cx = w / 2;
      const cy = h / 2;
      const baseR = Math.min(w, h) * 0.24;
      const col = isActiveFocus ? "82, 183, 136" : "224, 164, 88";
      for (let i = 0; i < 3; i++) {
        const wave = (t * 0.45 + i * 0.33) % 1;
        const r = baseR + wave * Math.min(w, h) * 0.26;
        const alpha = (1 - wave) * 0.16;
        ctx.strokeStyle = `rgba(${col}, ${alpha.toFixed(3)})`;
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.stroke();
      }
    }

    rafId = requestAnimationFrame(frame);
  }

  function kick() {
    if (fxMode === "off") {
      const c1 = document.getElementById("studio-fx-canvas");
      const c2 = document.getElementById("zen-fx-canvas");
      if (c1) c1.getContext("2d")?.clearRect(0, 0, c1.width, c1.height);
      if (c2) c2.getContext("2d")?.clearRect(0, 0, c2.width, c2.height);
      if (rafId) { cancelAnimationFrame(rafId); rafId = null; }
      return;
    }
    if (!rafId && activeCanvas()) {
      rafId = requestAnimationFrame(frame);
    }
  }

  function setMode(mode) {
    fxMode = mode || "rain";
    particles = [];
    kick();
  }

  function setFocusActive(active) {
    isActiveFocus = !!active;
  }

  document.addEventListener("visibilitychange", () => { if (!document.hidden) kick(); });

  return { setMode, setFocusActive, kick };
})();
