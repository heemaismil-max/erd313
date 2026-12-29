(function () {
  var css = document.createElement("style");
  css.textContent = [
    ".tafri-panel{max-width:46rem;margin:0 auto;padding:18px 16px 64px;direction:rtl;text-align:right}",
    ".tafri-head{margin:0 0 14px}",
    ".tafri-title{font-size:1.05rem;line-height:1.6;margin:0 0 4px;font-weight:700}",
    ".tafri-sub{margin:0;opacity:.72;font-size:.86rem;line-height:1.6}",
    ".tafri-play{display:flex;align-items:center;gap:12px;margin:16px 0 22px;padding:12px 14px;border:1px solid rgba(0,0,0,.14);border-radius:12px;background:rgba(0,0,0,.02);direction:rtl}",
    ".tafri-play button{font:inherit;padding:8px 18px;border-radius:999px;border:1px solid rgba(0,0,0,.16);background:#fff;color:inherit;opacity:.55;cursor:not-allowed;white-space:nowrap;flex:0 0 auto}",
    ".tafri-play span{font-size:.82rem;opacity:.7;line-height:1.5}",
    ".tafri-body p{margin:0 0 1.05em;font-size:1rem;line-height:1.95;user-select:text;-webkit-user-select:text}",
    ".tafri-body h3{margin:1.7em 0 .6em;font-size:.95rem;line-height:1.7;font-weight:700;opacity:.85;direction:rtl;unicode-bidi:plaintext;text-align:right}",
    ".tafri-body h3:first-child{margin-top:0}",
    ".tafri-unread{opacity:.82;font-style:normal}",
    ".tafri-state{opacity:.7;font-size:.9rem;padding:12px 0}"
    ,".backbar{direction:rtl}"
    ,".backbar .backbtn{direction:rtl;display:inline-flex;align-items:center;gap:6px}",
    "@media (max-width:480px){.tafri-panel{padding:14px 14px 56px}.tafri-body p{font-size:.98rem;line-height:1.9}}"
  ].join("\n");
  document.head.appendChild(css);

  var seen = {};

  function render(host) {
    var id = host.getAttribute("data-lecture");
    if (!id || seen[id] === host) return;
    seen[id] = host;
    host.innerHTML = '<p class="tafri-state">…جاري تحميل التفريغ</p>';
    fetch(new URL("data/transcripts/" + id + ".json", document.baseURI).toString())
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.blocks) { host.innerHTML = '<p class="tafri-state">التفريغ مش متاح للمحاضرة دي.</p>'; return; }
        var unread = {};
        (d.unread || []).forEach(function (i) { unread[i] = 1; });
        var html = '<div class="tafri-head">';
        if (d.title) html += '<p class="tafri-title">' + esc(d.title) + "</p>";
        if (d.subtitle) html += '<p class="tafri-sub">' + esc(d.subtitle) + "</p>";
        html += "</div>";
        html += '<div class="tafri-play"><button type="button" disabled aria-disabled="true">\u25b6 شغّل</button>' +
                "<span>التسجيل الصوتي للتفريغ لسه بيتسجل، وهيشتغل هنا أول ما يوصل.</span></div>";
        html += '<div class="tafri-body">';
        d.blocks.forEach(function (b, i) {
          var cls = unread[i] ? ' class="tafri-unread"' : "";
          if (b.kind === "heading") html += '<h3 dir="rtl"' + cls + ">" + esc(b.text) + "</h3>";
          else html += "<p" + cls + ">" + esc(b.text) + "</p>";
        });
        html += "</div>";
        host.innerHTML = html;
      })
      .catch(function () { host.innerHTML = '<p class="tafri-state">التفريغ مش متاح دلوقتي.</p>'; });
  }

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function scan() {
    var hosts = document.querySelectorAll(".tafri-panel[data-lecture]");
    for (var i = 0; i < hosts.length; i++) render(hosts[i]);
  }

  var mo = new MutationObserver(scan);
  document.addEventListener("DOMContentLoaded", function () {
    scan();
    mo.observe(document.body, { childList: true, subtree: true });
  });
  if (document.readyState !== "loading") { scan(); mo.observe(document.body, { childList: true, subtree: true }); }
})();
