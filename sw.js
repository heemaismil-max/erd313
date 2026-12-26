// Three rules, by what the request is.
//   A page (the HTML navigation) is network first: a new build has to land on the next open, and the
//   cached copy is only the answer when the network has none.
//   The bundle, the stylesheet and the images carry the build number or a content hash in their own
//   URL, so a cached copy can never pair with a newer page: those are served from the cache with no
//   request at all, and a repeat open costs the page and nothing else.
//   The question data keeps stable names but is scoped to the build by the cache name itself: a new
//   build starts an empty cache and refetches, so within a build the cached copy is always the
//   right one and needs no request at all.
const CACHE = 'erd313-v190';
const CORE = ["./","./main.js?v=190","./main.css?v=190","./data/index.csv","./data/slim.csv","./Model3D-MYWPRR4L.js","./chunk-EQNTMEXM.js"];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  // The origin is shared with other sites: only our own old caches are removed.
  e.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith('erd313-') && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

/** A URL whose name changes when its contents change: ?v=NNN, or an eight-character hash. */
const versioned = (url) => /\?v=/.test(url.search) || /-[A-Z0-9]{8}\.[a-z0-9]+$/i.test(url.pathname);

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  // Only our own files, never the accounts server, and never a sign-in return address.
  if (e.request.method !== 'GET' || !url.href.startsWith(self.registration.scope) || url.searchParams.has('code')) return;

  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).then((res) => {
      if (res.ok) {
        const copy = res.clone();
        e.waitUntil(caches.open(CACHE).then((c) => c.put(e.request, copy)));
      }
      return res;
    }).catch(() => caches.match(e.request).then((hit) => hit || caches.match('./'))));
    return;
  }

  e.respondWith(caches.open(CACHE).then(async (cache) => {
    const hit = await cache.match(e.request);
    if (hit && (versioned(url) || url.pathname.includes('/data/'))) return hit;
    const fresh = fetch(e.request).then((res) => {
      if (res && res.ok) return cache.put(e.request, res.clone()).then(() => res);
      return res;
    }).catch(() => null);
    if (hit) { e.waitUntil(fresh); return hit; }
    const res = await fresh;
    return res || Response.error();
  }));
});
