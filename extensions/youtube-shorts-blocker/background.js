// SlashFocus MV3 Background Sync Worker
const API_URL = "http://127.0.0.1:7742/api/ext-rules";

async function syncRules() {
  try {
    const res = await fetch(API_URL, { cache: "no-store" });
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();
    await chrome.storage.local.set({
      slashfocusState: {
        online: true,
        enabled: !!data.enabled,
        mode: data.mode || "LOCKED",
        pomodoro_active: !!data.pomodoro_active,
        pomodoro_task: data.pomodoro_task || "",
        pomodoro_remaining_sec: data.pomodoro_remaining_sec || 0,
        active_domains: Array.isArray(data.active_domains) ? data.active_domains : ["youtube.com/shorts"],
        ts: Date.now()
      }
    });
  } catch (e) {
    // Offline fallback: always keep YouTube Shorts blocked 24/7
    const cur = await chrome.storage.local.get("slashfocusState");
    const prev = cur.slashfocusState || {};
    await chrome.storage.local.set({
      slashfocusState: {
        online: false,
        enabled: true,
        mode: prev.mode || "LOCKED",
        pomodoro_active: false,
        pomodoro_task: "",
        pomodoro_remaining_sec: 0,
        active_domains: ["youtube.com/shorts"],
        ts: Date.now()
      }
    });
  }
}

chrome.runtime.onInstalled.addListener(() => {
  chrome.alarms.create("slashfocusSync", { periodInMinutes: 0.1 });
  syncRules();
});

chrome.runtime.onStartup.addListener(() => {
  chrome.alarms.create("slashfocusSync", { periodInMinutes: 0.1 });
  syncRules();
});

chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name === "slashfocusSync") syncRules();
});

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg && msg.type === "SYNC_NOW") {
    syncRules().then(() => sendResponse({ ok: true }));
    return true;
  }
});

// Fast 4s poll while service worker is awake for instant Focus lock/unlock
setInterval(syncRules, 4000);
syncRules();
