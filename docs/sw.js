/* Battery Guardian — Service Worker
   Handles offline caching and (where supported) background sync. */

const CACHE = 'battery-guardian-v1';
const ASSETS = ['/', '/index.html', '/manifest.json'];

// ── Install: pre-cache app shell ──────────────────────────────────────────────
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE).then(cache => cache.addAll(ASSETS))
  );
  self.skipWaiting();
});

// ── Activate: clean old caches ────────────────────────────────────────────────
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))
    )
  );
  self.clients.claim();
});

// ── Fetch: serve from cache, fall back to network ─────────────────────────────
self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request).then(cached => cached || fetch(event.request))
  );
});

// ── Push notifications (if server-side push is set up in the future) ──────────
self.addEventListener('push', event => {
  const data = event.data ? event.data.json() : {};
  event.waitUntil(
    self.registration.showNotification(data.title || '⚡ Battery Guardian', {
      body: data.body || 'Battery alert!',
      icon: '/icons/icon-192.png',
      badge: '/icons/icon-192.png',
      tag: 'battery-guardian',
      renotify: true,
    })
  );
});
