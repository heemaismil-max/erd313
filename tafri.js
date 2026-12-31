(function () {
  var css = document.createElement("style");
  css.textContent = [
    ".tafri-panel{max-width:46rem;margin:0 auto;padding:18px 16px 64px;direction:rtl;text-align:right}",
    ".tafri-head{margin:0 0 14px}",
    ".tafri-title{font-size:1.05rem;line-height:1.6;margin:0 0 4px;font-weight:700}",
    ".tafri-sub{margin:0;opacity:.72;font-size:.86rem;line-height:1.6}",
    ".tafri-play{display:flex;align-items:center;gap:12px;margin:16px 0 22px;padding:12px 14px;border:1px solid rgba(0,0,0,.14);border-radius:12px;background:rgba(0,0,0,.02);direction:rtl}",
    ".tafri-play button{font:inherit;padding:8px 18px;border-radius:999px;border:1px solid rgba(0,0,0,.16);background:#fff;color:#231c18;cursor:pointer;white-space:nowrap;flex:0 0 auto}",
    ".tafri-play button[disabled]{opacity:.55;cursor:not-allowed}",
    ".tafri-play span{font-size:.82rem;opacity:.7;line-height:1.5}",
    ".tafri-time{font-variant-numeric:tabular-nums;font-size:.8rem;opacity:.65;margin-inline-start:auto;white-space:nowrap;direction:ltr;unicode-bidi:isolate;text-align:left}",
    ".tafri-body p{margin:0 0 1.05em;font-size:1rem;line-height:1.95;user-select:text;-webkit-user-select:text}",
    ".tafri-body h3{margin:1.7em 0 .6em;font-size:.95rem;line-height:1.7;font-weight:700;opacity:.85;direction:rtl;unicode-bidi:plaintext;text-align:right}",
    ".tafri-body h3:first-child{margin-top:0}",
    ".tafri-unread{opacity:.82;font-style:normal}",
    ".tafri-state{opacity:.7;font-size:.9rem;padding:12px 0}",
    ".backbar{direction:rtl}",
    ".backbar .backbtn{direction:rtl;display:inline-flex;align-items:center;gap:6px}",
    "@media (max-width:480px){.tafri-panel{padding:14px 14px 56px}.tafri-body p{font-size:.98rem;line-height:1.9}}"
  ].join("\n");
  document.head.appendChild(css);

  var seen = {};

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function mmss(t) {
    if (!isFinite(t) || t < 0) t = 0;
    var m = Math.floor(t / 60), s = Math.floor(t % 60);
    return m + ":" + (s < 10 ? "0" : "") + s;
  }

  function wire(host, audio) {
    var btn = host.querySelector(".tafri-btn");
    var time = host.querySelector(".tafri-time");
    if (!btn) return;
    var el = new Audio();
    el.preload = "metadata";
    el.src = new URL("data/transcripts/audio/" + audio.file, document.baseURI).toString() +
             (audio.sha ? "?h=" + encodeURIComponent(audio.sha) : "");
    var total = Number(audio.durationSeconds) || 0;
    time.textContent = "0:00 / " + mmss(total);
    el.addEventListener("timeupdate", function () {
      time.textContent = mmss(el.currentTime) + " / " + mmss(el.duration || total);
    });
    el.addEventListener("play", function () { btn.textContent = "\u23f8 \u0625\u064a\u0642\u0627\u0641"; });
    el.addEventListener("pause", function () { btn.textContent = "\u25b6 \u0634\u063a\u0651\u0644 \u0627\u0644\u062a\u0641\u0631\u064a\u063a"; });
    el.addEventListener("ended", function () { btn.textContent = "\u25b6 \u0634\u063a\u0651\u0644 \u0627\u0644\u062a\u0641\u0631\u064a\u063a"; });
    el.addEventListener("error", function () {
      btn.disabled = true;
      btn.textContent = "\u0627\u0644\u062a\u0633\u062c\u064a\u0644 \u0645\u0634 \u0648\u0635\u0644";
      time.textContent = "";
    });
    btn.addEventListener("click", function () {
      if (el.paused) { el.play(); } else { el.pause(); }
    });
  }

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
        if (d.audio && d.audio.file) {
          html += '<div class="tafri-play"><button type="button" class="tafri-btn">\u25b6 \u0634\u063a\u0651\u0644 \u0627\u0644\u062a\u0641\u0631\u064a\u063a</button>' +
                  '<span class="tafri-time"></span></div>';
        } else {
          html += '<div class="tafri-play"><button type="button" disabled aria-disabled="true">\u25b6 \u0634\u063a\u0651\u0644</button>' +
                  "<span>التسجيل الصوتي للتفريغ لسه بيتسجل، وهيشتغل هنا أول ما يوصل.</span></div>";
        }
        html += '<div class="tafri-body">';
        d.blocks.forEach(function (b, i) {
          var cls = unread[i] ? ' class="tafri-unread"' : "";
          if (b.kind === "heading") html += '<h3 dir="rtl"' + cls + ">" + esc(b.text) + "</h3>";
          else html += "<p" + cls + ">" + esc(b.text) + "</p>";
        });
        html += "</div>";
        host.innerHTML = html;
        if (d.audio && d.audio.file) wire(host, d.audio);
      })
      .catch(function () {
        host.innerHTML = '<p class="tafri-state">التفريغ مش وصل. الاتصال قطع قبل ما الملف يوصل.</p>' +
          '<p class="tafri-state"><button type="button" class="tafri-retry">حاول تاني</button></p>';
        var rb = host.querySelector('.tafri-retry');
        if (rb) rb.addEventListener('click', function () {
          delete seen[id];
          host.innerHTML = '<p class="tafri-state">…جاري تحميل التفريغ</p>';
          render(host);
        });
      });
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
