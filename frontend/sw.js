// Service Worker — offline caching for PWA
const CACHE_NAME = 'birthday-reminder-v2';
const ASSETS = [
  '/',
  '/index.html',
  '/contacts.html',
  '/calendar.html',
  '/stats.html',
  '/settings.html',
  '/css/style.css',
  '/js/app.js',
  '/js/dashboard.js',
  '/js/contacts.js',
  '/js/calendar.js',
  '/js/stats.js',
  '/js/settings.js',
  '/manifest.json',
];

// Install — cache static assets
self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(ASSETS)).catch(() => {})
  );
  self.skipWaiting();
});

// Activate — clean old caches
self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))
    )
  );
  self.clients.claim();
});

// Fetch — cache-first for assets, network-first for API
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (url.pathname.startsWith('/api/')) {
    // API calls: try network, don't cache
    e.respondWith(fetch(e.request).catch(() => new Response('{"error":"offline"}', {headers: {'Content-Type': 'application/json'}})));
  } else {
    // Static assets: cache-first
    e.respondWith(
      caches.match(e.request).then(cached => cached || fetch(e.request).then(resp => {
        const clone = resp.clone();
        caches.open(CACHE_NAME).then(cache => cache.put(e.request, clone));
        return resp;
      }).catch(() => caches.match('/index.html')))
    );
  }
});