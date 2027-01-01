/* ==========================================================================
   ENGAGE — THE YOUNGAGE | Shared Studio Shell Runtime (Zero Dependencies)
   Handles:
     1. Build version display (`window.ENGAGE_VERSION`)
     2. Service Worker registration + auto-update toast ("Refresh")
     3. PWA Install App button (`beforeinstallprompt` + iOS Safari tip)
     4. Adaptive Mobile/Tablet slide-over / bottom-sheet drawers
     5. Classroom Share & offline SVG QR Code modal (exact URL + activity)
     6. Keyboard accessibility (`Escape` closes drawers/modals)
   ========================================================================== */
(function () {
  "use strict";

  const params = new URLSearchParams(location.search);
  const isCapture = params.get("capture") === "1";
  const isStandalone =
    window.matchMedia("(display-mode: standalone)").matches ||
    window.navigator.standalone === true;
  const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;

  let deferredPrompt = null;
  let waitingWorker = null;
  let refreshing = false;

  /* ------------------------------------------------------------------------
     1. Minimal ISO/IEC 18004 QR Code Generator (Byte mode, EC Level L, V1-V10)
        100% offline, zero external CDN dependencies.
     ------------------------------------------------------------------------ */
  const QR = (function () {
    // (totalDataCodewords, ecPerBlock, numBlocksGroup1, dataPerBlockG1, numBlocksG2, dataPerBlockG2)
    // Source: ISO/IEC 18004 Table 9 (Error Correction Level L, Versions 1..10)
    const VER_TABLE = [
      null,
      [19, 7, 1, 19, 0, 0],
      [34, 10, 1, 34, 0, 0],
      [55, 15, 1, 55, 0, 0],
      [80, 20, 1, 80, 0, 0],
      [108, 26, 1, 108, 0, 0],
      [136, 18, 2, 68, 0, 0],
      [156, 20, 2, 78, 0, 0],
      [194, 24, 2, 97, 0, 0],
      [232, 30, 2, 116, 0, 0],
      [274, 18, 2, 68, 2, 69],
    ];
    const ALIGN_POS = [
      null,
      [],
      [6, 18],
      [6, 22],
      [6, 26],
      [6, 30],
      [6, 34],
      [6, 22, 38],
      [6, 24, 42],
      [6, 26, 46],
      [6, 28, 50],
    ];

    const GF_EXP = new Uint8Array(512);
    const GF_LOG = new Uint8Array(256);
    for (let i = 0, x = 1; i < 255; i++) {
      GF_EXP[i] = x;
      GF_LOG[x] = i;
      x <<= 1;
      if (x & 0x100) x ^= 0x11d;
    }
    for (let i = 255; i < 512; i++) GF_EXP[i] = GF_EXP[i - 255];

    const gfMul = (a, b) => (a === 0 || b === 0 ? 0 : GF_EXP[GF_LOG[a] + GF_LOG[b]]);

    function rsGenPoly(deg) {
      let poly = [1];
      for (let i = 0; i < deg; i++) {
        const next = new Array(poly.length + 1).fill(0);
        const factor = GF_EXP[i];
        for (let j = 0; j < poly.length; j++) {
          next[j] ^= poly[j];
          next[j + 1] ^= gfMul(poly[j], factor);
        }
        poly = next;
      }
      return poly;
    }

    function rsCompute(data, ecLen) {
      const gen = rsGenPoly(ecLen);
      const buf = new Uint8Array(data.length + ecLen);
      buf.set(data);
      for (let i = 0; i < data.length; i++) {
        const coef = buf[i];
        if (coef !== 0) {
          for (let j = 0; j < gen.length; j++) {
            buf[i + j] ^= gfMul(gen[j], coef);
          }
        }
      }
      return buf.slice(data.length);
    }

    function bchEncode(val, poly, dataBits, totalBits) {
      let d = val << (totalBits - dataBits);
      const polyBits = 32 - Math.clz32(poly);
      while (32 - Math.clz32(d) >= polyBits) {
        d ^= poly << (32 - Math.clz32(d) - polyBits);
      }
      return (val << (totalBits - dataBits)) | d;
    }

    function encodeBytes(text) {
      const bytes = new TextEncoder().encode(text);
      let ver = 0;
      for (let v = 1; v < VER_TABLE.length; v++) {
        const ccBits = v <= 9 ? 8 : 16;
        const neededBits = 4 + ccBits + bytes.length * 8;
        if (neededBits <= VER_TABLE[v][0] * 8) {
          ver = v;
          break;
        }
      }
      if (!ver) return null; // Too long for V10

      const [dataCw, ecLen, b1, d1, b2, d2] = VER_TABLE[ver];
      const ccBits = ver <= 9 ? 8 : 16;
      const bits = [];
      const pushBits = (val, n) => {
        for (let i = n - 1; i >= 0; i--) bits.push((val >>> i) & 1);
      };
      pushBits(0b0100, 4); // Byte mode
      pushBits(bytes.length, ccBits);
      for (const b of bytes) pushBits(b, 8);
      const maxBits = dataCw * 8;
      const term = Math.min(4, maxBits - bits.length);
      for (let i = 0; i < term; i++) bits.push(0);
      while (bits.length % 8 !== 0) bits.push(0);

      const cw = [];
      for (let i = 0; i < bits.length; i += 8) {
        let byte = 0;
        for (let j = 0; j < 8; j++) byte = (byte << 1) | bits[i + j];
        cw.push(byte);
      }
      const pads = [0xec, 0x11];
      let pi = 0;
      while (cw.length < dataCw) cw.push(pads[pi++ % 2]);

      const dataBlocks = [];
      const ecBlocks = [];
      let off = 0;
      for (let i = 0; i < b1; i++) {
        const blk = cw.slice(off, off + d1);
        off += d1;
        dataBlocks.push(blk);
        ecBlocks.push(rsCompute(blk, ecLen));
      }
      for (let i = 0; i < b2; i++) {
        const blk = cw.slice(off, off + d2);
        off += d2;
        dataBlocks.push(blk);
        ecBlocks.push(rsCompute(blk, ecLen));
      }

      const interleaved = [];
      const maxD = Math.max(d1, d2);
      for (let i = 0; i < maxD; i++) {
        for (const blk of dataBlocks) if (i < blk.length) interleaved.push(blk[i]);
      }
      for (let i = 0; i < ecLen; i++) {
        for (const blk of ecBlocks) interleaved.push(blk[i]);
      }
      return { ver, cw: interleaved };
    }

    function makeMatrix(text) {
      const enc = encodeBytes(text);
      if (!enc) return null;
      const { ver, cw } = enc;
      const size = ver * 4 + 17;
      const grid = Array.from({ length: size }, () => new Int8Array(size)); // 0 empty, 1 dark, -1 light
      const isFunc = Array.from({ length: size }, () => new Uint8Array(size));

      const setMod = (r, c, dark, func) => {
        if (r < 0 || c < 0 || r >= size || c >= size) return;
        grid[r][c] = dark ? 1 : -1;
        if (func) isFunc[r][c] = 1;
      };

      const drawFinder = (r0, c0) => {
        for (let dr = -1; dr <= 7; dr++) {
          for (let dc = -1; dc <= 7; dc++) {
            const r = r0 + dr, c = c0 + dc;
            if (r < 0 || c < 0 || r >= size || c >= size) continue;
            const inOuter = dr >= 0 && dr <= 6 && dc >= 0 && dc <= 6;
            const dark =
              inOuter &&
              (dr === 0 || dr === 6 || dc === 0 || dc === 6 || (dr >= 2 && dr <= 4 && dc >= 2 && dc <= 4));
            setMod(r, c, dark, true);
          }
        }
      };

      const drawAlign = (rc, cc) => {
        for (let dr = -2; dr <= 2; dr++) {
          for (let dc = -2; dc <= 2; dc++) {
            const d = Math.max(Math.abs(dr), Math.abs(dc));
            setMod(rc + dr, cc + dc, d === 0 || d === 2, true);
          }
        }
      };

      drawFinder(0, 0);
      drawFinder(0, size - 7);
      drawFinder(size - 7, 0);

      for (let i = 8; i < size - 8; i++) {
        setMod(6, i, i % 2 === 0, true);
        setMod(i, 6, i % 2 === 0, true);
      }

      const aps = ALIGN_POS[ver];
      for (const r of aps) {
        for (const c of aps) {
          if ((r <= 8 && c <= 8) || (r <= 8 && c >= size - 9) || (r >= size - 9 && c <= 8)) continue;
          drawAlign(r, c);
        }
      }

      setMod(size - 8, 8, true, true); // Dark module

      // Reserve format info
      for (let i = 0; i < 9; i++) {
        if (!isFunc[8][i]) setMod(8, i, false, true);
        if (!isFunc[i][8]) setMod(i, 8, false, true);
      }
      for (let i = 0; i < 8; i++) {
        setMod(8, size - 1 - i, false, true);
        if (i < 7) setMod(size - 1 - i, 8, false, true);
      }

      // Version info (V7+)
      if (ver >= 7) {
        const vb = bchEncode(ver, 0x1f25, 6, 18);
        for (let i = 0; i < 18; i++) {
          const bit = ((vb >>> i) & 1) === 1;
          const a = Math.floor(i / 3);
          const b = (i % 3) + size - 11;
          setMod(a, b, bit, true);
          setMod(b, a, bit, true);
        }
      }

      // Place data bits (zigzag right-to-left)
      let bitIdx = 0;
      const totalBits = cw.length * 8;
      let up = true;
      for (let col = size - 1; col >= 1; col -= 2) {
        if (col === 6) col--;
        for (let i = 0; i < size; i++) {
          const r = up ? size - 1 - i : i;
          for (let j = 0; j < 2; j++) {
            const c = col - j;
            if (isFunc[r][c]) continue;
            let bit = 0;
            if (bitIdx < totalBits) {
              bit = (cw[bitIdx >> 3] >>> (7 - (bitIdx & 7))) & 1;
              bitIdx++;
            }
            // Mask pattern 0: (r + c) % 2 === 0
            if ((r + c) % 2 === 0) bit ^= 1;
            setMod(r, c, bit === 1, false);
          }
        }
        up = !up;
      }

      // Write format info for EC Level L (01) + Mask 0 (000) -> BCH ^ 0x5412
      const fmt = bchEncode((0b01 << 3) | 0, 0x537, 5, 15) ^ 0x5412;
      for (let i = 0; i <= 5; i++) setMod(8, i, ((fmt >>> i) & 1) === 1, true);
      setMod(8, 7, ((fmt >>> 6) & 1) === 1, true);
      setMod(8, 8, ((fmt >>> 7) & 1) === 1, true);
      setMod(7, 8, ((fmt >>> 8) & 1) === 1, true);
      for (let i = 9; i < 15; i++) setMod(14 - i, 8, ((fmt >>> i) & 1) === 1, true);

      for (let i = 0; i < 8; i++) setMod(size - 1 - i, 8, ((fmt >>> i) & 1) === 1, true);
      for (let i = 8; i < 15; i++) setMod(8, size - 15 + i, ((fmt >>> i) & 1) === 1, true);

      return { size, grid };
    }

    function toSvg(text, quiet = 3) {
      const m = makeMatrix(text);
      if (!m) return null;
      const total = m.size + quiet * 2;
      const rects = [];
      for (let r = 0; r < m.size; r++) {
        for (let c = 0; c < m.size; c++) {
          if (m.grid[r][c] === 1) {
            rects.push(`<rect x="${c + quiet}" y="${r + quiet}" width="1" height="1"/>`);
          }
        }
      }
      return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${total} ${total}" shape-rendering="crispEdges" role="img" aria-label="QR Code for sharing this page"><rect width="${total}" height="${total}" fill="#FFFFFF"/><g fill="#0F172A">${rects.join("")}</g></svg>`;
    }

    return { toSvg, makeMatrix };
  })();

  /* ------------------------------------------------------------------------
     2. Toast notification (auto-update & status feedback)
     ------------------------------------------------------------------------ */
  let toastEl = null;
  let toastTimer = null;
  function showToast(message, actionLabel, onAction, opts) {
    if (isCapture) return;
    if (toastTimer) {
      clearTimeout(toastTimer);
      toastTimer = null;
    }
    if (toastEl) toastEl.remove();
    toastEl = document.createElement("div");
    toastEl.className = "erp-update-toast";
    toastEl.setAttribute("role", "status");
    const span = document.createElement("span");
    span.textContent = message;
    toastEl.appendChild(span);
    if (actionLabel && typeof onAction === "function") {
      const act = document.createElement("button");
      act.type = "button";
      act.className = "erp-btn primary sm";
      act.textContent = actionLabel;
      act.addEventListener("click", () => onAction());
      toastEl.appendChild(act);
    }
    const close = document.createElement("button");
    close.type = "button";
    close.className = "erp-btn sm";
    close.textContent = "×";
    close.setAttribute("aria-label", "Dismiss");
    close.addEventListener("click", () => {
      if (toastTimer) {
        clearTimeout(toastTimer);
        toastTimer = null;
      }
      if (toastEl) {
        toastEl.remove();
        toastEl = null;
      }
    });
    toastEl.appendChild(close);
    document.body.appendChild(toastEl);
    if (opts && opts.durationMs > 0) {
      toastTimer = setTimeout(() => {
        if (toastEl) {
          toastEl.remove();
          toastEl = null;
        }
        toastTimer = null;
      }, opts.durationMs);
    }
  }

  /* ------------------------------------------------------------------------
     3. Share / Classroom QR Code Modal
     ------------------------------------------------------------------------ */
  let modalEl = null;
  function closeModal() {
    if (modalEl) {
      modalEl.remove();
      modalEl = null;
    }
  }

  const PUBLIC_WEB_BASE = "https://srivenkateshnadapana.github.io/engage-robotics-studio/";

  function isNativeShell() {
    if (window.__TAURI__ || window.__TAURI_INTERNALS__) return true;
    if (window.Capacitor && typeof window.Capacitor.isNativePlatform === "function" && window.Capacitor.isNativePlatform()) return true;
    return /^(capacitor|tauri):$/i.test(location.protocol);
  }

  function buildShareUrl() {
    if (isNativeShell()) {
      const page = location.pathname.split("/").pop() || "dashboard.html";
      const sp = new URLSearchParams(location.search);
      sp.delete("capture");
      sp.delete("clean");
      const qs = sp.toString();
      return PUBLIC_WEB_BASE + page + (qs ? "?" + qs : "");
    }
    const u = new URL(location.href);
    u.searchParams.delete("capture");
    u.searchParams.delete("clean");
    return u.toString();
  }

  function openShareModal(opts = {}) {
    closeModal();
    const url = opts.url || buildShareUrl();
    const title = opts.title || document.title.replace(/^ENGAGE\s*[—–-]\s*/i, "");
    const qrSvg = QR.toSvg(url);

    modalEl = document.createElement("div");
    modalEl.className = "erp-modal-backdrop";
    modalEl.addEventListener("click", (e) => {
      if (e.target === modalEl) closeModal();
    });

    const isLocal = /^(localhost|127\.0\.0\.1)$/i.test(location.hostname);
    const localNote = isLocal
      ? `<div class="erp-modal-note">Opening on a tablet or phone? Use the live GitHub Pages URL for classroom scanning, since <code>${location.hostname}</code> only works on this PC.</div>`
      : "";

    modalEl.innerHTML = `
      <div class="erp-modal" role="dialog" aria-modal="true" aria-label="Share link">
        <div class="erp-modal-hd">
          <strong>${opts.heading || "Share Activity / Classroom Link"}</strong>
          <button type="button" class="erp-btn sm" data-close-modal aria-label="Close">×</button>
        </div>
        <div class="erp-modal-body">
          ${opts.tipOnly ? `<p class="erp-modal-desc">${opts.tipOnly}</p>` : `
            <p class="erp-modal-desc">${title}</p>
            ${qrSvg ? `<div class="erp-qr-box">${qrSvg}</div>` : ""}
            <div class="erp-share-row">
              <input type="text" class="erp-input" id="engageShareInput" readonly value="${url.replace(/"/g, "&quot;")}" />
              <button type="button" class="erp-btn primary" id="engageCopyBtn">Copy</button>
            </div>
            ${navigator.share ? `<button type="button" class="erp-btn" id="engageNativeShareBtn" style="width:100%;">Share via Device...</button>` : ""}
            ${localNote}
          `}
        </div>
      </div>
    `;
    document.body.appendChild(modalEl);

    modalEl.querySelector("[data-close-modal]")?.addEventListener("click", closeModal);
    const copyBtn = modalEl.querySelector("#engageCopyBtn");
    if (copyBtn) {
      copyBtn.addEventListener("click", async () => {
        const inp = modalEl.querySelector("#engageShareInput");
        try {
          await navigator.clipboard.writeText(url);
        } catch {
          inp.select();
          document.execCommand("copy");
        }
        copyBtn.textContent = "Copied!";
        setTimeout(() => (copyBtn.textContent = "Copy"), 1600);
      });
    }
    const nativeBtn = modalEl.querySelector("#engageNativeShareBtn");
    if (nativeBtn) {
      nativeBtn.addEventListener("click", () => {
        navigator.share({ title: document.title, url }).catch(() => {});
      });
    }
  }

  function openIosInstallTip() {
    openShareModal({
      heading: "Install on iPhone / iPad",
      tipOnly:
        "In Safari, tap the <strong>Share</strong> icon (square with arrow) and select <strong>Add to Home Screen</strong> to install ENGAGE Robotics Studio as a full-screen app.",
    });
  }

  /* ------------------------------------------------------------------------
     4. Install App Button (`beforeinstallprompt` + iOS fallback)
     ------------------------------------------------------------------------ */
  function syncInstallButtons() {
    const btns = document.querySelectorAll("[data-engage-install]");
    btns.forEach((btn) => {
      if (isStandalone) {
        btn.style.display = "none";
      } else if (deferredPrompt || isIOS) {
        btn.style.display = "";
      } else {
        btn.style.display = "none";
      }
    });
  }

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredPrompt = e;
    syncInstallButtons();
  });

  window.addEventListener("appinstalled", () => {
    deferredPrompt = null;
    syncInstallButtons();
    showToast("ENGAGE Studio installed on this device.");
  });

  /* ------------------------------------------------------------------------
     5. Responsive Slide-Over / Bottom-Sheet Drawers
     ------------------------------------------------------------------------ */
  let backdropEl = null;
  function closeDrawers() {
    document.body.classList.remove("drawer-left-open", "drawer-right-open");
    if (backdropEl) backdropEl.classList.remove("is-open");
  }

  function toggleDrawer(side) {
    const cls = side === "right" ? "drawer-right-open" : "drawer-left-open";
    const other = side === "right" ? "drawer-left-open" : "drawer-right-open";
    const willOpen = !document.body.classList.contains(cls);
    document.body.classList.remove(other);
    document.body.classList.toggle(cls, willOpen);
    if (backdropEl) backdropEl.classList.toggle("is-open", willOpen);
  }

  function initDrawers() {
    backdropEl = document.querySelector(".erp-backdrop");
    if (!backdropEl) {
      backdropEl = document.createElement("div");
      backdropEl.className = "erp-backdrop";
      document.body.appendChild(backdropEl);
    }
    backdropEl.addEventListener("click", closeDrawers);

    document.querySelectorAll("[data-drawer-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => toggleDrawer(btn.dataset.drawerToggle));
    });
    document.querySelectorAll("[data-drawer-close]").forEach((btn) => {
      btn.addEventListener("click", closeDrawers);
    });

    // Auto-close mobile drawers when selecting a nav tab on Dashboard
    document.querySelectorAll(".erp-rail .tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (window.innerWidth <= 820) closeDrawers();
      });
    });

    // Auto-close mobile drawers when rotating back to wide desktop
    window.addEventListener("resize", () => {
      if (window.innerWidth >= 1100) closeDrawers();
    });
  }

  /* ------------------------------------------------------------------------
     6. Service Worker Registration + Auto-Update Check
     ------------------------------------------------------------------------ */
  function registerServiceWorker() {
    if (isCapture) return;
    if (!("serviceWorker" in navigator)) return;
    // Never cache stale HTML/JS via Service Worker inside native Android APK or Windows Tauri app!
    if (isNativeShell()) {
      navigator.serviceWorker.getRegistrations().then((regs) => regs.forEach((r) => r.unregister())).catch(() => {});
      return;
    }
    if (location.protocol !== "https:" && location.protocol !== "http:") return;

    navigator.serviceWorker.addEventListener("controllerchange", () => {
      if (refreshing) return;
      refreshing = true;
      location.reload();
    });

    window.addEventListener("load", () => {
      navigator.serviceWorker
        .register("./sw.js", { scope: "./" })
        .then((reg) => {
          const promptUpdate = (sw) => {
            waitingWorker = sw;
            showToast("New version available", "Refresh", () => {
              if (waitingWorker) waitingWorker.postMessage({ type: "SKIP_WAITING" });
            });
          };

          if (reg.waiting && navigator.serviceWorker.controller) {
            promptUpdate(reg.waiting);
          }

          reg.addEventListener("updatefound", () => {
            const newSw = reg.installing;
            if (!newSw) return;
            newSw.addEventListener("statechange", () => {
              if (newSw.state === "installed" && navigator.serviceWorker.controller) {
                promptUpdate(newSw);
              }
            });
          });

          // Check for updates silently every 30 min & when returning to tab
          setInterval(() => reg.update().catch(() => {}), 30 * 60 * 1000);
          document.addEventListener("visibilitychange", () => {
            if (!document.hidden) reg.update().catch(() => {});
          });
        })
        .catch(() => {});
    });
  }

  /* ------------------------------------------------------------------------
     7. Mobile/Tablet Overflow `•••` Action Sheet (Share, Dark, Install, Custom)
     ------------------------------------------------------------------------ */
  let extraActions = [];
  let sheetEl = null;

  function closeActionSheet() {
    if (sheetEl) {
      sheetEl.remove();
      sheetEl = null;
    }
  }

  function registerActions(actions) {
    if (Array.isArray(actions)) extraActions = actions;
  }

  function openActionSheet() {
    closeActionSheet();
    closeDrawers();
    const isDark = document.body.classList.contains("dark");
    const themeBtn = document.querySelector("#btnThemeDash, #btnThemeSb, #btnThemeSc3d, #btnTheme, #btnThemeApp");

    sheetEl = document.createElement("div");
    sheetEl.className = "app-sheet-backdrop";
    sheetEl.addEventListener("click", (e) => {
      if (e.target === sheetEl) closeActionSheet();
    });

    const customHtml = extraActions.length
      ? extraActions
          .map(
            (a, idx) =>
              `<button type="button" class="app-sheet-item" data-act-idx="${idx}">${a.icon || ""}${a.label}</button>`
          )
          .join("") + `<div class="app-sheet-sep"></div>`
      : "";

    const canInstall = !isStandalone && (deferredPrompt || isIOS);

    sheetEl.innerHTML = `
      <div class="app-sheet" role="dialog" aria-modal="true" aria-label="Menu">
        <div class="app-sheet-grabber"></div>
        <div class="app-sheet-title">
          <span>Menu &amp; Options</span>
          <button type="button" class="erp-btn sm" data-close-sheet aria-label="Close">×</button>
        </div>
        ${customHtml}
        <button type="button" class="app-sheet-item" data-sheet-share>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><path d="M14 14h3v3h-3zM18 18h3v3h-3zM18 14h3v2M14 19v2"/></svg>
          Share / QR Code
        </button>
        ${
          themeBtn
            ? `<button type="button" class="app-sheet-item" data-sheet-theme>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
          Switch to ${isDark ? "Light" : "Dark"} Mode
        </button>`
            : ""
        }
        ${
          canInstall
            ? `<button type="button" class="app-sheet-item" data-sheet-install>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3v12m0 0l-4-4m4 4l4-4M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg>
          Install App
        </button>`
            : ""
        }
        <div class="app-sheet-sep"></div>
        <a class="app-sheet-item" href="dashboard.html">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 10.5L12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>
          Home
        </a>
        <a class="app-sheet-item" href="dashboard.html#activities">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>
          All Activities (66)
        </a>
        <a class="app-sheet-item" href="smart_circuit_sandbox.html">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8" cy="8" r="1.5"/><circle cx="16" cy="8" r="1.5"/><circle cx="8" cy="16" r="1.5"/><circle cx="16" cy="16" r="1.5"/></svg>
          Circuit Sandbox
        </a>
        <a class="app-sheet-item" href="smart_circuit_studio.html">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
          Smart Circuit 3D (50)
        </a>
        <a class="app-sheet-item" href="studio3d.html">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>
          Straws &amp; Sticks 3D (16)
        </a>
      </div>
    `;
    document.body.appendChild(sheetEl);

    sheetEl.querySelector("[data-close-sheet]")?.addEventListener("click", closeActionSheet);
    sheetEl.querySelectorAll("[data-act-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.dataset.actIdx);
        closeActionSheet();
        if (extraActions[idx] && typeof extraActions[idx].onClick === "function") {
          extraActions[idx].onClick();
        }
      });
    });
    sheetEl.querySelector("[data-sheet-share]")?.addEventListener("click", () => {
      closeActionSheet();
      openShareModal();
    });
    sheetEl.querySelector("[data-sheet-theme]")?.addEventListener("click", () => {
      closeActionSheet();
      themeBtn?.click();
    });
    sheetEl.querySelector("[data-sheet-install]")?.addEventListener("click", async () => {
      closeActionSheet();
      if (deferredPrompt) {
        deferredPrompt.prompt();
        const { outcome } = await deferredPrompt.userChoice;
        if (outcome === "accepted") deferredPrompt = null;
        syncInstallButtons();
      } else if (isIOS) {
        openIosInstallTip();
      }
    });
  }

  /* ------------------------------------------------------------------------
     7b. Cross-Page Navigation Stack & Native Android Back-Button Handler
         Prevents touch swipe-back / hardware Back from closing the app or
         refreshing back into index.html -> Home splash loop.
     ------------------------------------------------------------------------ */
  const NAV_STACK_KEY = "engage_nav_stack_v1";
  const LAST_TAB_KEY = "engage_last_dash_tab_v1";
  const backHandlers = [];
  let lastExitTapAt = 0;
  let nativeBackBound = false;

  function pageNameFromPath(pathname) {
    const file = (pathname || "").split("/").pop() || "index.html";
    return file.toLowerCase();
  }

  function isDashboardPage() {
    return pageNameFromPath(location.pathname) === "dashboard.html";
  }

  function getCurrentRelativeUrl() {
    const file = (location.pathname || "").split("/").pop() || "dashboard.html";
    if (file.toLowerCase() === "dashboard.html") {
      const sp = new URLSearchParams(location.search);
      sp.set("skipIntro", "1");
      sp.delete("capture");
      const hash = location.hash || "#page-" + getLastDashTab();
      return `dashboard.html?${sp.toString()}${hash}`;
    }
    return file + location.search + location.hash;
  }

  function readNavStack() {
    try {
      const arr = JSON.parse(sessionStorage.getItem(NAV_STACK_KEY) || "[]");
      return Array.isArray(arr) ? arr : [];
    } catch {
      return [];
    }
  }

  function writeNavStack(arr) {
    try {
      sessionStorage.setItem(NAV_STACK_KEY, JSON.stringify(arr.slice(-20)));
    } catch {}
  }

  function pushNavEntry(url) {
    if (!url || /^index\.html(?:[?#]|$)/i.test(url)) return;
    const stack = readNavStack();
    if (stack[stack.length - 1] !== url) {
      stack.push(url);
      writeNavStack(stack);
    }
  }

  function saveLastDashTab(tab) {
    if (!tab) return;
    try {
      sessionStorage.setItem(LAST_TAB_KEY, tab);
    } catch {}
  }

  function getLastDashTab() {
    try {
      return sessionStorage.getItem(LAST_TAB_KEY) || "home";
    } catch {
      return "home";
    }
  }

  function navigate(url) {
    if (!url) return;
    pushNavEntry(getCurrentRelativeUrl());
    location.href = url;
  }

  function registerBackHandler(fn) {
    if (typeof fn === "function" && !backHandlers.includes(fn)) {
      backHandlers.push(fn);
    }
  }

  function goBack() {
    // 1. Transient UI overlays owned by engage_app.js
    if (sheetEl) {
      closeActionSheet();
      return true;
    }
    if (modalEl) {
      closeModal();
      return true;
    }
    if (
      document.body.classList.contains("drawer-left-open") ||
      document.body.classList.contains("drawer-right-open")
    ) {
      closeDrawers();
      return true;
    }

    // 2. Page-specific back handlers (LIFO: modals -> sub-panels -> tab history)
    for (let i = backHandlers.length - 1; i >= 0; i--) {
      try {
        if (backHandlers[i]() === true) return true;
      } catch {}
    }

    // 3. Inside any sub-workspace (Sandbox, Smart Circuit 3D, Straws & Sticks 3D):
    //    always navigate cleanly back to previous screen or Dashboard (skip splash!).
    if (!isDashboardPage()) {
      const cur = getCurrentRelativeUrl();
      const stack = readNavStack();
      while (stack.length) {
        const prev = stack.pop();
        if (prev && prev !== cur && !/^index\.html(?:[?#]|$)/i.test(prev)) {
          writeNavStack(stack);
          location.replace(prev);
          return true;
        }
      }
      writeNavStack([]);
      location.replace("dashboard.html?skipIntro=1#page-" + getLastDashTab());
      return true;
    }

    // 4. On Dashboard Home with no overlays & no sub-tab left:
    //    double-back-to-exit guard inside native Android Capacitor shell!
    const cap = window.Capacitor;
    const isCapNative = Boolean(
      cap && typeof cap.isNativePlatform === "function" && cap.isNativePlatform()
    );
    if (isCapNative) {
      const now = Date.now();
      if (now - lastExitTapAt < 2000) {
        const appPlugin = cap.Plugins && cap.Plugins.App;
        if (appPlugin && typeof appPlugin.exitApp === "function") {
          appPlugin.exitApp();
        }
      } else {
        lastExitTapAt = now;
        showToast("Tap back again to exit", null, null, { durationMs: 2000 });
      }
      return true;
    }
    return false;
  }

  function initLinkTracking() {
    document.addEventListener("click", (e) => {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
      if (!a) return;
      const href = a.getAttribute("href") || "";
      if (!href || href.startsWith("#") || /^(https?:|mailto:|tel:|javascript:|data:)/i.test(href)) return;
      if (a.target === "_blank" || a.hasAttribute("download")) return;
      if (!/\.html(?:[?#]|$)/i.test(href)) return;
      // Record current page right before navigating to another studio HTML page
      const targetFile = href.split(/[?#]/)[0].split("/").pop().toLowerCase();
      if (targetFile !== pageNameFromPath(location.pathname)) {
        pushNavEntry(getCurrentRelativeUrl());
      } else if (isDashboardPage() && href.includes("#page-")) {
        // Keep hash jumps on dashboard.html inside history cleanly
        pushNavEntry(getCurrentRelativeUrl());
      }
    });
  }

  function initNativeBackButton() {
    if (nativeBackBound) return;
    const cap = window.Capacitor;
    const appPlugin = cap && cap.Plugins && cap.Plugins.App;
    if (!appPlugin || typeof appPlugin.addListener !== "function") return;
    nativeBackBound = true;
    try {
      appPlugin.addListener("backButton", () => {
        goBack();
      });
    } catch {}
    try {
      appPlugin.addListener("appStateChange", (state) => {
        if (state && state.isActive) {
          document.dispatchEvent(new CustomEvent("engage:resume"));
        }
      });
    } catch {}
  }

  /* ------------------------------------------------------------------------
     8. Boot on DOM Ready
     ------------------------------------------------------------------------ */
  function boot() {
    const ver = window.ENGAGE_VERSION || "";
    if (ver) {
      document.querySelectorAll("#appVersionBadge, [data-engage-version]").forEach((el) => {
        el.textContent = ver;
      });
    }

    initDrawers();
    initLinkTracking();
    syncInstallButtons();

    initNativeBackButton();
    if (!nativeBackBound) {
      setTimeout(initNativeBackButton, 150);
      setTimeout(initNativeBackButton, 600);
      document.addEventListener("deviceready", initNativeBackButton, { once: true });
    }

    document.querySelectorAll("[data-engage-install]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (deferredPrompt) {
          deferredPrompt.prompt();
          const { outcome } = await deferredPrompt.userChoice;
          if (outcome === "accepted") deferredPrompt = null;
          syncInstallButtons();
        } else if (isIOS) {
          openIosInstallTip();
        }
      });
    });

    document.querySelectorAll("[data-engage-share]").forEach((btn) => {
      btn.addEventListener("click", () => openShareModal());
    });

    document.querySelectorAll("[data-engage-more]").forEach((btn) => {
      btn.addEventListener("click", () => openActionSheet());
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        goBack();
      }
    });

    registerServiceWorker();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }

  window.EngageApp = {
    openShareModal,
    closeModal,
    openActionSheet,
    closeActionSheet,
    registerActions,
    toggleDrawer,
    closeDrawers,
    showToast,
    navigate,
    goBack,
    registerBackHandler,
    saveLastDashTab,
    getLastDashTab,
    qrToSvg: QR.toSvg,
  };
})();
