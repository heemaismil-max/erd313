// GitHub Pages answers a shared deep link (/erd313/l/R36) with 404.html, under the URL that was
// asked for. This file is what that page loads, and all it does is put the reader on the real page.
//
// It used to load the whole app here instead, and that cost two things on the path he shares links
// to: the app fetched the question index and registered the service worker against /erd313/l/ (so
// the worker asked for /erd313/l/sw.js, which is a 404), and then the real page loaded and fetched
// everything a second time. Nothing here starts the app: one document, one boot.
(function () {
    var here = (document.currentScript && document.currentScript.src) || location.href;
    // The folder this file was served from, as a path: the script's URL is absolute, and comparing
    // an absolute URL with location.pathname never matches.
    var base = new URL(here).pathname.replace(/[^/]*$/, '');
    var path = location.pathname || '';
    var search = location.search || '';
    if (path.indexOf(base) !== 0) { location.replace(base + search); return; }
    var route = path.slice(base.length).replace(/^\/+/, '');
    if (!route || route === 'index.html' || route === '404.html' || route === '200.html') {
        location.replace(base + search);
        return;
    }
    location.replace(base + search + '#/' + route);
})();
