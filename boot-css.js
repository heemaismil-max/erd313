/* The rest of the stylesheet, without blocking the first paint.

   The boot screen is styled by the inline block in index.html, so there is
   something on screen from the first byte. This inserts main.css once the
   document has parsed - before main.js, which is also deferred, runs - and tells
   the app whether the stylesheet landed, so the app can wait for it rather than
   painting itself unstyled. Inline script is forbidden by the page's CSP, which
   is why this is a file. */
(function () {
  var w = (window.__erdCss = { state: 'pending', waiters: [], on: function (f) {
    this.state === 'pending' ? this.waiters.push(f) : f(this.state);
  } });
  function settle(state) {
    if (w.state !== 'pending') return;
    w.state = state;
    w.waiters.forEach(function (f) { try { f(state); } catch (e) {} });
    w.waiters = [];
  }
  try {
    var s = document.currentScript || document.querySelector('script[src*="boot-css.js"]');
    var m = s && s.src ? /[?&]v=([A-Za-z0-9._-]+)/.exec(s.src) : null;
    var l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = './main.css' + (m ? '?v=' + m[1] : '');
    l.addEventListener('load', function () { settle('ok'); });
    l.addEventListener('error', function () { settle('fail'); });
    (document.head || document.documentElement).appendChild(l);
  } catch (e) {
    settle('fail');
  }
})();
