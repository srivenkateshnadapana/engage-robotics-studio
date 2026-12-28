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
  function showToast(message, actionLabel, onAction) {
    if (isCapture) return;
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
      if (toastEl) {
        toastEl.remove();
        toastEl = null;
      }
    });
    toastEl.appendChild(close);
    document.body.appendChild(toastEl);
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

  function buildShareUrl() {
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
     7. Boot on DOM Ready
     ------------------------------------------------------------------------ */
  function boot() {
    const ver = window.ENGAGE_VERSION || "";
    if (ver) {
      document.querySelectorAll("#appVersionBadge, [data-engage-version]").forEach((el) => {
        el.textContent = ver;
      });
    }

    initDrawers();
    syncInstallButtons();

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

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (modalEl) {
          closeModal();
        } else if (
          document.body.classList.contains("drawer-left-open") ||
          document.body.classList.contains("drawer-right-open")
        ) {
          closeDrawers();
        }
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
    toggleDrawer,
    closeDrawers,
    showToast,
    qrToSvg: QR.toSvg,
  };
})();
