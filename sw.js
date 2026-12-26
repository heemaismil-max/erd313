// Three rules, by what the request is.
//   A page (the HTML navigation) is network first: a new build has to land on the next open, and the
//   cached copy is only the answer when the network has none.
//   The bundle, the stylesheet and the images carry the build number or a content hash in their own
//   URL, so a cached copy can never pair with a newer page: those are served from the cache with no
//   request at all, and a repeat open costs the page and nothing else.
//   The question data keeps stable names but is scoped to the build by the cache name itself: a new
//   build starts an empty cache and refetches, so within a build the cached copy is always the
//   right one and needs no request at all.
const CACHE = 'erd313-v244';
const CORE = ["./","./main.js?v=244","./main.css?v=244","./chunk-M2LNCUF7.js","./chunk-LY5TTIIH.js","./data/index.csv","./manifest.json"];

// A sign-in return, a magic link, a recovery link: never cached, never answered from a cache. These
// are one-time secrets, and a cached copy of one is a link that has already been used.
const AUTH_PARAMS = ['code', 'error', 'error_code', 'error_description', 'token_hash', 'type', 'access_token', 'refresh_token'];

self.addEventListener('install', (e) => {
  // Taking over at once, for now. The safer arrangement - the new worker waits until a visible update
  // bar asks for the swap - is Phase 7 section 2, and it lands in the same build that adds that bar:
  // a worker that waits with no bar to press means a student keeps testing an old bundle and thinks
  // nothing changed. The message handler below is already here for that build.
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('message', (e) => {
  if (e.data === 'SKIP_WAITING' || (e.data && e.data.type === 'SKIP_WAITING')) self.skipWaiting();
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
  if (e.request.method !== 'GET' || !url.href.startsWith(self.registration.scope)) return;
  if (AUTH_PARAMS.some((p) => url.searchParams.has(p))) return;

  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).then((res) => {
      if (res.ok) {
        // One copy of the shell, under './': storing the answer under each path it was asked for
        // filled the cache with the same HTML once per route.
        const copy = res.clone();
        e.waitUntil(caches.open(CACHE).then((c) => c.put('./', copy)).catch(() => {}));
      }
      return res;
    }).catch(() => caches.match('./').then((hit) => hit || Response.error())));
    return;
  }

  e.respondWith(caches.open(CACHE).then(async (cache) => {
    const hit = await cache.match(e.request);
    if (hit && (versioned(url) || url.pathname.includes('/data/'))) return hit;
    const fresh = fetch(e.request).then((res) => {
      if (res && res.ok) return cache.put(e.request, res.clone()).then(() => res).catch(() => res);
      return res;
    }).catch(() => null);
    if (hit) { e.waitUntil(fresh); return hit; }
    const res = await fresh;
    return res || Response.error();
  }));
});
