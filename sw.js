/* ==========================================================================
   ENGAGE — THE YOUNGAGE | Service Worker (Network-First + Auto-Update)
   Relative paths ensure identical operation on localhost AND GitHub Pages.
   SW_VERSION is auto-bumped on every build by tools/build_pages_bundle.py.
   ========================================================================== */
const SW_VERSION = "v2026.12.30-01";
const CACHE_NAME = "engage-studio-" + SW_VERSION;

const PRECACHE_URLS = [
  "./",
  "./dashboard.html",
  "./smart_circuit_sandbox.html",
  "./smart_circuit_studio.html",
  "./studio3d.html",
  "./manifest.webmanifest",
  "./assets/engage_erp.css",
  "./assets/engage_app.js",
  "./assets/engage_version.js",
  "./brand/Logo%20Transparent.png",
  "./brand/Icon%20Watermark.png",
  "./brand/icons/favicon-32.png",
  "./brand/icons/favicon.ico",
  "./brand/icons/icon-192.png",
  "./brand/icons/icon-512.png",
  "./brand/icons/apple-touch-icon.png"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) =>
      Promise.allSettled(
        PRECACHE_URLS.map((url) =>
          cache.add(new Request(url, { cache: "reload" })).catch(() => {})
        )
      )
    )
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((k) => k.startsWith("engage-studio-") && k !== CACHE_NAME)
          .map((k) => caches.delete(k))
      )
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") {
    self.skipWaiting();
  }
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  // Never intercept local REST API routes
  if (url.pathname.includes("/api/")) return;

  const isStaticAsset = /\.(?:glb|png|jpe?g|svg|webp|woff2?)$/i.test(url.pathname);

  if (isStaticAsset) {
    // Stale-While-Revalidate for heavy 3D GLBs and brand images
    event.respondWith(
      caches.open(CACHE_NAME).then(async (cache) => {
        const cached = await cache.match(req, { ignoreSearch: false });
        const netPromise = fetch(req).then((res) => {
          if (res && res.ok) cache.put(req, res.clone());
          return res;
        }).catch(() => cached);
        return cached || netPromise;
      })
    );
    return;
  }

  // Network-First for HTML, CSS, JS, JSON, and manifest so updates roll out immediately
  event.respondWith(
    fetch(req, { cache: "no-cache" })
      .then((res) => {
        if (res && res.ok) {
          const clone = res.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(req, clone));
        }
        return res;
      })
      .catch(async () => {
        const cached = await caches.match(req, { ignoreSearch: true });
        if (cached) return cached;
        if (req.mode === "navigate") {
          return (await caches.match("./dashboard.html")) || Response.error();
        }
        return Response.error();
      })
  );
});
