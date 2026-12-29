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

  // Check ./latest.json (generated on every GitHub Release / Pages build!)
  async function checkForUpdates() {
    const cur = window.ENGAGE_VERSION || "v0.0.0";
    if (location.protocol !== "http:" && location.protocol !== "https:") {
      return { ok: false, current: cur, latest: cur, hasUpdate: false, notes: "Offline / local file mode" };
    }
    try {
      const resp = await fetch("./latest.json?t=" + Date.now(), { cache: "no-store" });
      if (!resp.ok) throw new Error("No manifest");
      const meta = await resp.json();
      const latest = meta.version || cur;
      const hasUpdate = Boolean(latest && latest !== cur);
      if (hasUpdate && isNotifsEnabled()) {
        pushNotification({
          id: "upd_" + latest,
          title: `Update ${latest} available`,
          body: meta.notes || "A newer version of ENGAGE Robotics Studio is ready to install.",
          kind: "update",
          time: meta.releaseDate || "Today",
        });
      }
      return { ok: true, current: cur, latest, hasUpdate, notes: meta.notes || "", downloads: meta.downloads || {} };
    } catch {
      return { ok: false, current: cur, latest: cur, hasUpdate: false, notes: "Could not check right now." };
    }
  }

  window.EngageBackend = {
    mode: "local", // switch to "lan" or "cloud" later when school logins go live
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
  };
})();
