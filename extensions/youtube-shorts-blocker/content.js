(() => {
  const host = (location.hostname || "").toLowerCase().replace(/^www\./, "");
  // Never interfere with local dashboard or localhost dev tools
  if (!host || host === "127.0.0.1" || host === "localhost" || host.startsWith("192.168.")) return;

  let lastBlockedKey = "";
  let cachedState = {
    online: true,
    enabled: true,
    mode: "LOCKED",
    pomodoro_active: false,
    active_domains: ["youtube.com/shorts"]
  };

  function matchesRule(pattern) {
    const p = (pattern || "").toLowerCase().trim().replace(/^www\./, "");
    if (!p) return false;
    const slash = p.indexOf("/");
    if (slash > -1) {
      const pHost = p.slice(0, slash);
      const pPath = p.slice(slash);
      const hostOk = host === pHost || host.endsWith("." + pHost);
      return hostOk && (location.pathname || "").toLowerCase().startsWith(pPath);
    }
    return host === p || host.endsWith("." + p);
  }

  function showOfflineFallback(pattern) {
    document.documentElement.innerHTML = `
      <head><title>Blocked · SlashFocus</title></head>
      <body style="margin:0;background:#0B0C0C;color:#F5F2EB;font-family:Georgia,serif;display:flex;align-items:center;justify-content:center;min-height:100vh;text-align:center;padding:32px;">
        <div style="max-width:620px;border:1px solid #E6C260;padding:42px 36px;border-radius:14px;">
          <div style="font-family:Consolas,monospace;color:#E6C260;letter-spacing:0.16em;font-size:13px;margin-bottom:14px;">SLASHFOCUS · 5-SECOND PAUSE</div>
          <h1 style="font-size:34px;margin:0 0 14px;">ACCESS BLOCKED (${pattern}).</h1>
          <p style="font-family:Segoe UI,sans-serif;color:#9CA3AF;font-size:16px;line-height:1.6;">
            You caught the impulse mid-air. Take a 5-second breath, drink some water, and return to your real block.
          </p>
        </div>
      </body>`;
  }

  function enforceNow() {
    const domains = Array.isArray(cachedState.active_domains) ? cachedState.active_domains : ["youtube.com/shorts"];
    let matched = "";
    // Always protect against YouTube Shorts 24/7 while enabled
    if (cachedState.enabled !== false && (host === "youtube.com" || host.endsWith(".youtube.com")) && (location.pathname || "").startsWith("/shorts")) {
      matched = "youtube.com/shorts";
    } else if (cachedState.enabled !== false) {
      for (const pat of domains) {
        if (matchesRule(pat)) {
          matched = pat;
          break;
        }
      }
    }
    if (!matched) return;

    const key = matched + "|" + location.href;
    if (lastBlockedKey === key) return;
    lastBlockedKey = key;

    document.querySelectorAll("video, audio").forEach((el) => {
      try { el.pause(); el.muted = true; } catch {}
    });

    const isShorts = matched.includes("shorts");
    const hitUrl = isShorts
      ? "http://127.0.0.1:7742/api/shorts-hit"
      : "http://127.0.0.1:7742/api/rule-hit?pattern=" + encodeURIComponent(matched);
    const reason = cachedState.pomodoro_active ? "pomodoro" : (cachedState.mode === "SLEEP_LOCK" ? "sleep" : (isShorts ? "shorts" : "rule"));
    const target = `http://127.0.0.1:7742/?blocked=${encodeURIComponent(reason)}&host=${encodeURIComponent(matched)}`;

    fetch(hitUrl, { mode: "no-cors" })
      .then(() => { location.replace(target); })
      .catch(() => { showOfflineFallback(matched); });
  }

  function loadAndEnforce() {
    try {
      chrome.storage.local.get("slashfocusState", (res) => {
        if (res && res.slashfocusState) cachedState = res.slashfocusState;
        enforceNow();
      });
    } catch {
      enforceNow();
    }
  }

  try {
    chrome.storage.onChanged.addListener((changes, area) => {
      if (area === "local" && changes.slashfocusState && changes.slashfocusState.newValue) {
        cachedState = changes.slashfocusState.newValue;
        lastBlockedKey = "";
        enforceNow();
      }
    });
    chrome.runtime.sendMessage({ type: "SYNC_NOW" }, () => { void chrome.runtime.lastError; });
  } catch {}

  loadAndEnforce();
  window.addEventListener("yt-navigate-start", enforceNow, true);
  window.addEventListener("yt-navigate-finish", enforceNow, true);
  window.addEventListener("popstate", enforceNow, true);
  setInterval(enforceNow, 900);
})();
