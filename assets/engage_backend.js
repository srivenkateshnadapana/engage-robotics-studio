/* ==========================================================================
   ENGAGE — THE YOUNGAGE | Pluggable Backend, Profile, Progress & Update API
   Works 100% offline/local today; ready to connect to local SQLite LAN server
   or remote Firebase/Cloudflare endpoint later without changing UI code.
   ========================================================================== */
(function () {
  "use strict";

  const KEYS = {
    PROFILE: "engage_user_profile",
    ONBOARDED: "engage_onboarded_v2",
    WALKTHROUGH: "engage_walkthrough_done_v2",
    SPLASH_OFF: "engage_splash_disabled",
    NOTIFS_OFF: "engage_notifs_disabled",
    PROGRESS: "engage_completed_activities",
    MY_BUILDS: "engage_my_custom_builds",
    NOTIFS: "engage_notifications_v1",
    LAST_ACT: "engage_last_activity",
  };

  function safeRead(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch {
      return fallback;
    }
  }
  function safeWrite(key, val) {
    try {
      localStorage.setItem(key, JSON.stringify(val));
    } catch {}
  }

  // User Profile (bypass mode by default until school backend goes live)
  function getProfile() {
    return safeRead(KEYS.PROFILE, {
      mode: "guest",
      role: "student",
      name: "Builder",
      grade: null,
      state: "",
      district: "",
      mandal: "",
      city: "",
      school: "",
      code: "",
    });
  }
  function saveProfile(p) {
    safeWrite(KEYS.PROFILE, p);
    safeWrite(KEYS.ONBOARDED, true);
  }
  function isOnboarded() {
    return Boolean(safeRead(KEYS.ONBOARDED, false));
  }
  function isWalkthroughDone() {
    return Boolean(safeRead(KEYS.WALKTHROUGH, false));
  }
  function setWalkthroughDone(v) {
    safeWrite(KEYS.WALKTHROUGH, Boolean(v));
  }
  function isSplashEnabled() {
    return !safeRead(KEYS.SPLASH_OFF, false);
  }
  function setSplashEnabled(enabled) {
    safeWrite(KEYS.SPLASH_OFF, !enabled);
  }
  function isNotifsEnabled() {
    return !safeRead(KEYS.NOTIFS_OFF, false);
  }
  function setNotifsEnabled(enabled) {
    safeWrite(KEYS.NOTIFS_OFF, !enabled);
  }

  // Completed Activities Progress
  function getCompleted() {
    return safeRead(KEYS.PROGRESS, []);
  }
  function toggleCompleted(actKey) {
    const list = getCompleted();
    const idx = list.indexOf(actKey);
    if (idx >= 0) list.splice(idx, 1);
    else list.push(actKey);
    safeWrite(KEYS.PROGRESS, list);
    return list;
  }
  function isCompleted(actKey) {
    return getCompleted().includes(actKey);
  }

  // Saved Custom Prototypes (Blank Prototyping Lab)
  function getMyBuilds() {
    return safeRead(KEYS.MY_BUILDS, []);
  }
  function saveMyBuild(name, layout) {
    const list = getMyBuilds();
    const entry = {
      id: "b_" + Date.now(),
      name: String(name || "Untitled Circuit").trim(),
      savedAt: new Date().toISOString(),
      partCount: (layout && layout.modules ? layout.modules.length : 0),
      layout,
    };
    list.unshift(entry);
    safeWrite(KEYS.MY_BUILDS, list.slice(0, 40));
    return entry;
  }
  function deleteMyBuild(id) {
    const list = getMyBuilds().filter((x) => x.id !== id);
    safeWrite(KEYS.MY_BUILDS, list);
    return list;
  }

  // Last opened activity (Continue Building card on Home)
  function setLastActivity(info) {
    safeWrite(KEYS.LAST_ACT, { ...info, at: new Date().toISOString() });
  }
  function getLastActivity() {
    return safeRead(KEYS.LAST_ACT, null);
  }

  // In-App Notifications & Update Alerts
  function getNotifications() {
    const def = [
      {
        id: "welcome_v2",
        title: "Welcome to ENGAGE Robotics Studio",
        body: "Explore 66 guided builds or design your own circuit in the Blank Prototyping Lab.",
        time: "Just now",
        read: false,
        kind: "info",
      },
    ];
    return safeRead(KEYS.NOTIFS, def);
  }
  function pushNotification(item) {
    const list = getNotifications();
    if (item.id && list.some((n) => n.id === item.id)) return list;
    list.unshift({
      id: item.id || "n_" + Date.now(),
      title: item.title,
      body: item.body || "",
      time: item.time || "Now",
      read: false,
      kind: item.kind || "info",
      url: item.url || "",
    });
    safeWrite(KEYS.NOTIFS, list.slice(0, 25));
    return list;
  }
  function markAllNotifsRead() {
    const list = getNotifications().map((n) => ({ ...n, read: true }));
    safeWrite(KEYS.NOTIFS, list);
    return list;
  }
  function getUnreadCount() {
    return getNotifications().filter((n) => !n.read).length;
  }

  const REMOTE_LATEST_URLS = [
    "https://github.com/srivenkateshnadapana/engage-robotics-studio/releases/latest/download/latest.json",
    "https://srivenkateshnadapana.github.io/engage-robotics-studio/latest.json",
  ];

  function detectPlatform() {
    if (window.__TAURI__ || window.__TAURI_INTERNALS__) return "Windows Desktop";
    if (window.Capacitor && typeof window.Capacitor.isNativePlatform === "function" && window.Capacitor.isNativePlatform()) {
      const p = (window.Capacitor.getPlatform && window.Capacitor.getPlatform()) || "mobile";
      return p.charAt(0).toUpperCase() + p.slice(1) + " App";
    }
    return "Web / PWA";
  }

  function parseSemver(v) {
    const m = String(v || "").trim().replace(/^v/i, "").match(/^(\d+)\.(\d+)\.(\d+)/);
    return m ? [Number(m[1]), Number(m[2]), Number(m[3])] : null;
  }

  function isNewerVersion(latest, current) {
    const a = parseSemver(latest);
    const b = parseSemver(current);
    if (a && b) {
      for (let i = 0; i < 3; i++) {
        if (a[i] > b[i]) return true;
        if (a[i] < b[i]) return false;
      }
      return false;
    }
    return Boolean(latest && current && latest !== current);
  }

  function pickDownloadUrl(meta) {
    const dl = (meta && meta.downloads) || {};
    const plat = detectPlatform().toLowerCase();
    if (plat.includes("android") && dl.android_apk) return dl.android_apk;
    if (plat.includes("windows") && dl.windows_exe) return dl.windows_exe;
    return dl.windows_exe || dl.android_apk || "https://github.com/srivenkateshnadapana/engage-robotics-studio/releases/latest";
  }

  // Always check LIVE GitHub Release / Pages latest.json (NEVER bundled stale ./latest.json inside APK/EXE!)
  let _lastCheckAt = 0;
  let _lastCheckResult = null;
  async function checkForUpdates(opts) {
    const force = Boolean(opts && opts.force);
    const now = Date.now();
    if (!force && _lastCheckResult && now - _lastCheckAt < 5 * 60 * 1000) {
      return _lastCheckResult;
    }
    const cur = window.ENGAGE_VERSION || "v0.0.0";
    const curDate = window.ENGAGE_BUILD_DATE || "";
    const platform = detectPlatform();

    if (location.protocol === "file:") {
      return { ok: false, current: cur, buildDate: curDate, platform, latest: cur, hasUpdate: false, notes: "Local file mode" };
    }

    let lastErr = null;
    for (const url of REMOTE_LATEST_URLS) {
      try {
        const resp = await fetch(`${url}?t=${Date.now()}`, { cache: "no-store" });
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const meta = await resp.json();
        const latest = meta.version || cur;
        const releaseDate = meta.releaseDate || meta.pub_date || "";
        const hasUpdate = isNewerVersion(latest, cur);
        const downloadUrl = pickDownloadUrl(meta);
        if (hasUpdate && isNotifsEnabled()) {
          pushNotification({
            id: "upd_" + latest,
            title: `Update ${latest} available`,
            body: meta.notes || "A newer version of ENGAGE Robotics Studio is ready to install.",
            kind: "update",
            time: releaseDate || "Today",
            url: downloadUrl,
          });
        }
        _lastCheckAt = Date.now();
        _lastCheckResult = {
          ok: true,
          current: cur,
          buildDate: curDate,
          platform,
          latest,
          releaseDate,
          hasUpdate,
          downloadUrl,
          notes: meta.notes || "",
          downloads: meta.downloads || {},
        };
        return _lastCheckResult;
      } catch (err) {
        lastErr = err;
      }
    }
    return {
      ok: false,
      current: cur,
      buildDate: curDate,
      platform,
      latest: cur,
      hasUpdate: false,
      notes: "Unable to reach update server (check internet connection).",
      error: String(lastErr || ""),
    };
  }

  function openExternalUrl(url) {
    if (!url) return;
    const a = document.createElement("a");
    a.href = url;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    a.style.display = "none";
    document.body.appendChild(a);
    a.click();
    setTimeout(() => a.remove(), 300);
  }

  // Safe Push Notification hook for Capacitor Android (activates once Firebase google-services.json is configured)
  function initPushHooks() {
    try {
      const cap = window.Capacitor;
      if (!cap || !cap.isNativePlatform || !cap.isNativePlatform()) return;
      const PN = cap.Plugins && cap.Plugins.PushNotifications;
      if (!PN) return;
      PN.addListener("pushNotificationReceived", (n) => {
        if (isNotifsEnabled()) {
          pushNotification({
            title: n.title || "ENGAGE Update",
            body: n.body || "",
            kind: "update",
            time: "Now",
          });
        }
      });
    } catch {}
  }
  initPushHooks();

  window.EngageBackend = {
    mode: "local", // switch to "lan" or "cloud" later when school logins go live
    detectPlatform,
    getProfile,
    saveProfile,
    isOnboarded,
    isWalkthroughDone,
    setWalkthroughDone,
    isSplashEnabled,
    setSplashEnabled,
    isNotifsEnabled,
    setNotifsEnabled,
    getCompleted,
    toggleCompleted,
    isCompleted,
    getMyBuilds,
    saveMyBuild,
    deleteMyBuild,
    setLastActivity,
    getLastActivity,
    getNotifications,
    pushNotification,
    markAllNotifsRead,
    getUnreadCount,
    checkForUpdates,
    openExternalUrl,
  };
})();
