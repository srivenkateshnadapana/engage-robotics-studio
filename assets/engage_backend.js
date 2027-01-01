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

  const GITHUB_API_LATEST =
    "https://api.github.com/repos/srivenkateshnadapana/engage-robotics-studio/releases/latest";
  const REMOTE_LATEST_URLS = [
    "https://github.com/srivenkateshnadapana/engage-robotics-studio/releases/latest/download/latest.json",
    "https://srivenkateshnadapana.github.io/engage-robotics-studio/latest.json",
  ];

  function normalizeTag(v) {
    const s = String(v || "").trim();
    if (!s) return "";
    return /^v/i.test(s) ? s : "v" + s;
  }

  function hasNativeInAppUpdater() {
    if (window.__TAURI__ && window.__TAURI__.core && typeof window.__TAURI__.core.invoke === "function") {
      return "windows_tauri";
    }
    const cap = window.Capacitor;
    if (cap && cap.Plugins && cap.Plugins.EngageUpdater && typeof cap.Plugins.EngageUpdater.downloadAndInstall === "function") {
      return "android_native";
    }
    return "none";
  }

  function metaFromGithubApi(data) {
    const ver = normalizeTag(data.tag_name || "");
    const assets = Array.isArray(data.assets) ? data.assets : [];
    const findUrl = (re) => {
      const a = assets.find((x) => x && typeof x.name === "string" && re.test(x.name));
      return a ? a.browser_download_url : "";
    };
    const exe = findUrl(/\.exe$/i);
    const msi = findUrl(/\.msi$/i);
    const apk = findUrl(/\.apk$/i);
    return {
      version: ver,
      releaseDate: data.published_at ? new Date(data.published_at).toLocaleString() : "",
      notes: data.name || `ENGAGE Robotics Studio ${ver}`,
      downloads: {
        windows_exe: exe,
        windows_msi: msi,
        android_apk: apk,
      },
    };
  }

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
    // Try GitHub REST API first (CORS-friendly & always contains exact asset download URLs),
    // then direct release latest.json, then Pages latest.json.
    const sources = [
      { url: GITHUB_API_LATEST, isApi: true },
      ...REMOTE_LATEST_URLS.map((url) => ({ url, isApi: false })),
    ];
    for (const src of sources) {
      try {
        const resp = await fetch(`${src.url}${src.url.includes("?") ? "&" : "?"}t=${Date.now()}`, { cache: "no-store" });
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const raw = await resp.json();
        const meta = src.isApi ? metaFromGithubApi(raw) : raw;
        const latest = normalizeTag(meta.version || cur);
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
          platforms: meta.platforms || {},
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

  // True in-app download & install for Android Capacitor (.apk) and Windows Tauri v2 (.exe/.msi)
  async function installUpdateInApp(info, onProgress) {
    const emit = (ev) => { if (typeof onProgress === "function") onProgress(ev); };
    const mode = hasNativeInAppUpdater();
    const url = (info && info.downloadUrl) || "";
    const ver = normalizeTag((info && info.latest) || "update");

    if (mode === "android_native") {
      if (!url || !/\.apk(?:[?#]|$)/i.test(url)) {
        return { ok: false, error: "Direct APK download URL is missing from this release." };
      }
      const plugin = window.Capacitor.Plugins.EngageUpdater;
      let handle = null;
      try {
        handle = await plugin.addListener("downloadProgress", (p) => {
          emit({
            status: p.status || "downloading",
            progress: typeof p.progress === "number" ? p.progress : 0,
            downloaded: p.downloaded || 0,
            total: p.total || 0,
            message: p.message || "Downloading APK...",
          });
        });
      } catch {}
      try {
        const res = await plugin.downloadAndInstall({
          url,
          fileName: `ENGAGE-Robotics-Studio-${ver}.apk`,
        });
        if (handle && typeof handle.remove === "function") handle.remove();
        if (res && res.needsPermission) {
          return {
            ok: false,
            needsPermission: true,
            message: 'Turn on "Allow from this source" in Android Settings, then return here and tap Install Now.',
          };
        }
        return {
          ok: true,
          started: Boolean(res && res.started),
          message: "Android installer opened. Tap Update to finish installing.",
        };
      } catch (err) {
        if (handle && typeof handle.remove === "function") handle.remove();
        return { ok: false, error: String((err && err.message) || err) };
      }
    }

    if (mode === "windows_tauri") {
      const { invoke, Channel } = window.__TAURI__.core;
      emit({ status: "connecting", progress: 0, downloaded: 0, total: 0, message: "Verifying signed Windows update..." });
      try {
        const meta = await invoke("plugin:updater|check");
        if (!meta || !meta.rid) {
          return {
            ok: false,
            error: "No signed Windows updater package found yet for this release (check TAURI_SIGNING_PRIVATE_KEY secret in GitHub).",
          };
        }
        let downloaded = 0;
        let total = 0;
        const ch = new Channel();
        ch.onmessage = (msg) => {
          if (!msg || !msg.event) return;
          if (msg.event === "Started") {
            total = (msg.data && msg.data.contentLength) || 0;
            emit({ status: "downloading", progress: 0, downloaded: 0, total, message: "Downloading signed update..." });
          } else if (msg.event === "Progress") {
            downloaded += (msg.data && msg.data.chunkLength) || 0;
            const pct = total > 0 ? Math.min(100, Math.round((downloaded * 100) / total)) : 0;
            emit({ status: "downloading", progress: pct, downloaded, total, message: "Downloading signed update..." });
          } else if (msg.event === "Finished") {
            emit({ status: "installing", progress: 100, downloaded, total: total || downloaded, message: "Installing & restarting app..." });
          }
        };
        await invoke("plugin:updater|download", { rid: meta.rid, onEvent: ch });
        emit({ status: "installing", progress: 100, downloaded, total: total || downloaded, message: "Launching Windows installer..." });
        await invoke("plugin:updater|install", { rid: meta.rid });
        return { ok: true, started: true, message: "Update installed. Restarting..." };
      } catch (err) {
        return { ok: false, error: String((err && err.message) || err) };
      }
    }

    // Web / PWA fallback
    if ("serviceWorker" in navigator) {
      const reg = await navigator.serviceWorker.getRegistration();
      if (reg && reg.waiting) {
        reg.waiting.postMessage({ type: "SKIP_WAITING" });
        return { ok: true, started: true, message: "Refreshing to the latest web version..." };
      }
      if (reg) await reg.update().catch(() => {});
    }
    return {
      ok: false,
      legacyApp: true,
      error: "This older installed build does not yet include the in-app installer. Install this release once to enable one-tap in-app updates.",
    };
  }

  async function installPendingAndroidUpdate() {
    const cap = window.Capacitor;
    if (!cap || !cap.Plugins || !cap.Plugins.EngageUpdater) {
      return { ok: false, error: "Android updater plugin unavailable." };
    }
    try {
      const res = await cap.Plugins.EngageUpdater.installDownloaded();
      if (res && res.needsPermission) {
        return {
          ok: false,
          needsPermission: true,
          message: 'Please enable "Allow from this source" in Settings, then tap Install Now again.',
        };
      }
      return { ok: true, started: true, message: "Android installer opened. Tap Update to finish." };
    } catch (err) {
      return { ok: false, error: String((err && err.message) || err) };
    }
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
    hasNativeInAppUpdater,
    installUpdateInApp,
    installPendingAndroidUpdate,
    openExternalUrl,
  };
})();
