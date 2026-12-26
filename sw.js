// Network first, so a new build is never hidden; the cache answers only when offline.
const CACHE = 'erd313-v141';
const CORE = ["./","./main.js?v=141","./main.css","./data/index.csv","./data/slim.csv","./Model3D-MYWPRR4L.js","./chunk-EQNTMEXM.js"];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  // The origin is shared with other sites: only our own old caches are removed.
  e.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith('erd313-') && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  // Only our own files, never the accounts server, and never a sign-in return address.
  if (e.request.method !== 'GET' || !url.href.startsWith(self.registration.scope) || url.searchParams.has('code')) return;
  e.respondWith(fetch(e.request).then((res) => {
    if (res.ok) {
      const copy = res.clone();
      e.waitUntil(caches.open(CACHE).then((c) => c.put(e.request, copy)));
    }
    return res;
  }).catch(() => caches.match(e.request).then((hit) => hit || (e.request.mode === 'navigate' ? caches.match('./') : Response.error()))));
});
