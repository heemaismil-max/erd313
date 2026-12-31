// Three rules, by what the request is.
//   A page (the HTML navigation) is network first: a new build has to land on the next open, and the
//   cached copy is only the answer when the network has none.
//   The bundle, the stylesheet and the images carry the build number or a content hash in their own
//   URL, so a cached copy can never pair with a newer page: those are served from the cache with no
//   request at all, and a repeat open costs the page and nothing else.
//   The question data keeps stable names but is scoped to the build by the cache name itself: a new
//   build starts an empty cache and refetches, so within a build the cached copy is always the
//   right one and needs no request at all.
const CACHE = 'erd313-v668';
// The recordings live in their own cache, whose name does not carry the build number: a new build
// must not make him download yesterday's lecture again. Their URL carries the recording's own size
// in bytes, so a re-recorded file is a different URL and finds an empty slot by itself.
const AUDIO = CACHE.replace(/-v[0-9]+$/, '-audio');
const BUILD = CACHE.replace("erd313-v656","");
// The routes: fetched after the first screen is up, not before it. Same cache, so a lecture
// read once is offline either way; this list is what fills in while he reads.
const DEFER = ["./AccountPage-E727894F.js","./Certs-DC188B07.js","./Exam-6A322584.js","./ExplainTab-BAF8BC89.js","./Lecture-58D8EA91.js","./Model3D-4B9D455A.js","./Paper-34DE9CAF.js","./Print-E6CAB75E.js","./PrivacyPage-716F327C.js","./Save-8B429586.js","./Week-83176054.js","./browse-B0AF101B.js","./chunk-36C59602.js","./chunk-3E49A75E.js","./chunk-5E208F4A.js","./chunk-7C8409FF.js","./corrections-D48714D1.js","./keep-5E6DDB2F.js","./progress-A3B265AF.js","./reports-8B716899.js"];
const CORE = ["./main.js?v=668","./main.css?v=668","./chunk-038A60BB.js","./chunk-1D0CC762.js","./chunk-4CCF64DB.js","./chunk-51E3B7CF.js","./chunk-59355C49.js","./chunk-820EEC13.js","./chunk-C4622D46.js","./chunk-CF5E073F.js","./chunk-E27DA731.js","./chunk-F5E63B2E.js","./chunk-FC67E20D.js","./phone-more.js","./data/index.csv","./data/coverage.json","./phone-more.js","./manifest.json"];

// A sign-in return, a magic link, a recovery link: never cached, never answered from a cache. These
// are one-time secrets, and a cached copy of one is a link that has already been used.
const AUTH_PARAMS = ['code', 'error', 'error_code', 'error_description', 'token_hash', 'type', 'access_token', 'refresh_token'];


/** Answer a media request from a stored full copy, honouring the Range header. */
async function ranged(full, request) {
  const type = full.headers.get('content-type') || 'audio/mp4';
  const range = request.headers.get('range');
  const m = range && /^bytes=(\d*)-(\d*)$/.exec(range.trim());
  if (!m) return full;
  const body = await full.clone().arrayBuffer();
  const size = body.byteLength;
  const start = m[1] ? Number(m[1]) : 0;
  const end = m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
  if (start >= size || start > end) return new Response(null, { status: 417, headers: { 'content-range': `bytes */${size}` } });
  return new Response(body.slice(start, end + 1), {
    status: 206,
    headers: {
      'content-type': type, 'accept-ranges': 'bytes',
      'content-range': `bytes ${start}-${end}/${size}`,
      'content-length': String(end - start + 1),
    },
  });
}

/** Keep one recording for offline, if the origin has room for it. */
async function downloadAudio(href) {
  const url = new URL(href, self.registration.scope);
  if (!url.pathname.includes('/data/explain/audio/')) return 'ignored';
  const cache = await caches.open(AUDIO);
  if (await cache.match(url.href, { ignoreVary: true })) return 'exists';
  let estimate = null;
  try { estimate = await navigator.storage.estimate(); } catch (err) {}
  const res = await fetch(new Request(url.href, { credentials: 'same-origin' })).catch(() => null);
  if (!res || !res.ok) return 'failed';
  const size = Number(res.headers.get('content-length') || 0);
  if (estimate && estimate.quota && typeof estimate.usage === 'number' && size) {
    const want = size * 1.2;
    let free = estimate.quota - estimate.usage;
    if (free < want) {
      const held = await cachedBytes(cache);
      if (free + held < want) return 'space';
      free += await evictOldest(cache, want - free);
      if (free < want) return 'space';
    }
  }
  await cache.put(url.href, res.clone()).catch(() => {});
  return 'stored';
}

/** Oldest recordings first, which is the order Cache keys come back in. */
async function evictOldest(cache, needBytes) {
  const keys = await cache.keys();
  let freed = 0;
  for (const request of keys) {
    const stored = await cache.match(request, { ignoreVary: true });
    const length = stored ? Number(stored.headers.get('content-length') || 0) : 0;
    await cache.delete(request);
    freed += length;
    if (freed >= needBytes) break;
  }
  return freed;
}

/** What the recordings cache holds right now, in bytes. */
async function cachedBytes(cache) {
  const keys = await cache.keys();
  let total = 0;
  for (const request of keys) {
    const stored = await cache.match(request, { ignoreVary: true });
    total += stored ? Number(stored.headers.get('content-length') || 0) : 0;
  }
  return total;
}

/** Tell the page what happened, so the reader sees a line instead of silence. */
async function tellClients(url, outcome) {
  const clients = await self.clients.matchAll({ includeUncontrolled: true, type: 'window' }).catch(() => []);
  for (const client of clients) {
    client.postMessage({ type: outcome === 'stored' || outcome === 'exists' ? 'AUDIO_STORED' : 'AUDIO_REFUSED', url, outcome });
  }
}

self.addEventListener('install', (e) => {
  // The new worker waits. Swapping the bundle out from under an open page is how a form submits into
  // a page that no longer exists; the page shows an update bar, and the bar sends SKIP_WAITING when
  // he taps it. The bar and this line are one change: a waiting worker with no bar to press means he
  // keeps testing an old bundle and reports the same bug twice.
  // cache: "reload" because the chunk names do not change between builds: a plain addAll
  // can be answered from the browser's HTTP cache with the previous build's file, and the
  // device then serves the old chunk for a build whose page is already new.
  e.waitUntil(caches.open(CACHE).then((c) => Promise.all(
    CORE.map((u) => c.add(new Request(u, { cache: "reload" })).catch(() => null)))));
});

/** The route chunks, one at a time, once the page is up. Never on a metered or slow link. */
let filling = null;
function fillDeferred() {
  if (filling) return filling;
  let conn = null;
  try {
    conn = self.navigator && self.navigator.connection;
  } catch (err) {}
  if (conn && (conn.saveData || /(^|-)2g$/.test(conn.effectiveType || "")))
    return Promise.resolve("skipped");
  filling = (async () => {
    const cache = await caches.open(CACHE);
    for (const url of DEFER) {
      try {
        if (await cache.match(url, { ignoreVary: true })) continue;
        await cache.add(new Request(url, { cache: "reload" }));
      } catch (err) {}
    }
    return "done";
  })();
  return filling;
}

self.addEventListener("message", (e) => {
  if (e.data === 'SKIP_WAITING' || (e.data && e.data.type === 'SKIP_WAITING')) self.skipWaiting();
  // The page's first screen is up: now the rest of the routes can come down.
  if (e.data && e.data.type === 'FILL_DEFERRED') e.waitUntil(fillDeferred());
  // The only way a recording is stored: the reader asked to keep this one.
  if (e.data && e.data.type === 'DOWNLOAD_AUDIO' && e.data.url) {
    e.waitUntil(downloadAudio(e.data.url).then((outcome) => tellClients(e.data.url, outcome)));
  }
});

self.addEventListener('activate', (e) => {
  // The origin is shared with other sites: only our own old caches are removed.
  e.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith('erd313-') && k !== CACHE && k !== AUDIO).map((k) => caches.delete(k))))
    .then(() => self.clients.claim())
    .then(() => new Promise((r) => setTimeout(r, 15000)))
    .then(() => fillDeferred().catch(() => null)));
});

/** A URL whose name changes when its contents change: ?v=NNN, or an eight-character hash. */
const versioned = (url) => /\?v=/.test(url.search) || /-[A-Z0-9]{8}\.[a-z0-9]+$/i.test(url.pathname);

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  // Only our own files, never the accounts server, and never a sign-in return address.
  if (e.request.method !== 'GET' || !url.href.startsWith(self.registration.scope)) return;
  if (AUTH_PARAMS.some((p) => url.searchParams.has(p))) return;

  // A lecture recording: kept in its own cache, which no build clears, and answered with real byte
  // ranges so the player can still seek and still resume where he left off. A media element always
  // asks with a Range header; a partial answer cannot be stored usefully, so the file is fetched
  // whole the first time and the slices are cut from the stored copy afterwards. The URL carries the
  // recording's own size, so a re-recorded file is a different URL and finds an empty slot by itself.
  // A lecture recording. Playback streams straight from the network and is never
  // stored: 467 MB of recordings will not fit an iPhone's origin quota, and a
  // cache.put that fails there fails silently, so every play re-downloaded the
  // file anyway. What is in the cache is what the reader asked for by name (the
  // page sends DOWNLOAD_AUDIO for a lecture he wants offline), and that copy is
  // served with real byte ranges so the player can still seek.
  if (url.pathname.includes('/data/explain/audio/')) {
    e.respondWith((async () => {
      const cache = await caches.open(AUDIO);
      const hit = await cache.match(e.request, { ignoreVary: true });
      if (!hit) return fetch(e.request);
      return ranged(hit, e.request);
    })());
    return;
  }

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
    if (hit && versioned(url)) return hit;
    // The question data keeps a stable name, so a data-only deploy used to sit behind the
    // cached copy until a new worker installed. It is stale-while-revalidate instead: the
    // student gets the copy at once and the fresh file replaces it in the background, so the
    // next open has it. Offline still falls back to the cached copy.
    if (hit && url.pathname.includes('/data/')) {
      e.waitUntil(fetch(new Request(e.request, { cache: 'no-store' }))
        .then((res) => (res && res.ok ? cache.put(e.request, res.clone()) : null))
        .catch(() => {}));
      return hit;
    }
    const fresh = fetch(e.request).then((res) => {
      if (res && res.ok) return cache.put(e.request, res.clone()).then(() => res).catch(() => res);
      return res;
    }).catch(() => null);
    if (hit) { e.waitUntil(fresh); return hit; }
    const res = await fresh;
    return res || Response.error();
  }));
});
