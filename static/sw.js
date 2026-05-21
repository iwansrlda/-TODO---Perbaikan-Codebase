/* ═══════════════════════════════════════════════════════════════
   SERVICE WORKER — PeTIK II Jombang PWA
   Strategy: Cache First untuk assets, Network First untuk pages
   ═══════════════════════════════════════════════════════════════ */
const CACHE_NAME = 'petik2-v1';
const CACHE_NAME_DYNAMIC = 'petik2-dynamic-v1';

// Asset yang di-cache saat install
const STATIC_ASSETS = [
  '/',
  '/beranda',
  '/tentang',
  '/program',
  '/static/css/style.css',
  '/static/js/main.js',
  '/static/img/logo-petik.jpeg',
  '/static/img/logo-petik-bulat.png',
  '/offline',
];

// ── INSTALL: cache static assets ────────────────────────────
self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(STATIC_ASSETS.filter(u => !u.includes('offline'))))
      .then(() => self.skipWaiting())
  );
});

// ── ACTIVATE: hapus cache lama ───────────────────────────────
self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys
        .filter(k => k !== CACHE_NAME && k !== CACHE_NAME_DYNAMIC)
        .map(k => caches.delete(k))
      )
    ).then(() => self.clients.claim())
  );
});

// ── FETCH: strategi caching ──────────────────────────────────
self.addEventListener('fetch', e => {
  const {request} = e;
  const url = new URL(request.url);

  // Skip non-GET, admin routes, API routes
  if (request.method !== 'GET') return;
  if (url.pathname.startsWith('/admin')) return;
  if (url.pathname.startsWith('/api')) return;

  // CSS/JS/Images: Cache First
  if (url.pathname.startsWith('/static/')) {
    e.respondWith(
      caches.match(request).then(cached => {
        if (cached) return cached;
        return fetch(request).then(res => {
          const clone = res.clone();
          caches.open(CACHE_NAME_DYNAMIC).then(c => c.put(request, clone));
          return res;
        });
      })
    );
    return;
  }

  // Pages: Network First, fallback cache
  e.respondWith(
    fetch(request)
      .then(res => {
        if (res.ok) {
          const clone = res.clone();
          caches.open(CACHE_NAME_DYNAMIC).then(c => c.put(request, clone));
        }
        return res;
      })
      .catch(() => caches.match(request).then(c => c || caches.match('/')))
  );
});