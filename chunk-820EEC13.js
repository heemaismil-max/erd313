import{u as m}from"./chunk-F5E63B2E.js";import{e as h}from"./chunk-4CCF64DB.js";import{b as c,c as p,d as f}from"./chunk-038A60BB.js";var u=c(p(),1),S=u.default.createContext(null);function i(){return u.default.useContext(S)}var d=c(p(),1);var n=c(f(),1),y="erd313.bar.dismissed",l="erd313.bar.seen";function w(o){if(!o)return"";let e=Date.parse(o);if(Number.isNaN(e))return"";let t=Math.max(0,Math.round((Date.now()-e)/1e3));if(t<45)return"just now";if(t<90)return"a minute ago";let r=Math.round(t/60);if(r<60)return`${r} minutes ago`;let a=Math.round(r/60);if(a<24)return a===1?"an hour ago":`${a} hours ago`;let s=Math.round(a/24);return s===1?"yesterday":`${s} days ago`}function v(o,e){if(typeof window!="undefined"&&window.__erd313StorageFailed)return"مش قادرين نحفظ على الجهاز ده: مساحة التخزين مقفولة أو مليانة. اللي بتعمله دلوقتي مش محفوظ وهيتضيع لو قفلت الصفحة. افتح الموقع في تاب عادي، أو سجّل الدخول عشان يتنحفظ في حسابك، أو احفظ نسخة من صفحة «تقدّمي» قبل ما تقفل الصفحة.";let t=o.status;if(!e)return"Saved on this phone only.";if(t.phase==="syncing")return t.pending>0?`Syncing \xB7 ${t.pending} to send`:"Syncing\u2026";if(t.phase==="offline")return t.pending>0?`Saved here \xB7 ${t.pending} waiting for a connection`:"Offline \xB7 saved on this phone";if(t.phase==="error")return`Saved here \xB7 syncing is paused${t.error?`: ${t.error}`:""}`;if(t.pending>0)return`Saved here \xB7 ${t.pending} waiting to sync`;if(t.phase==="guest")return"Saved here \xB7 not syncing yet";let r=w(t.lastSyncedAt);return r?`Synced with your account ${r}`:"Synced with your account"}function g({className:o}){let e=i();if(!e)return null;if(!e.auth.user&&!window.__erd313StorageFailed)return null;let t=(e.sync&&e.sync.status)||{phase:"guest"},r=t.phase==="error"?"is-bad":t.phase==="offline"||t.pending>0?"is-wait":"is-ok";return(0,n.jsxs)("p",{className:`acct-save ${r} ${o||""}`,role:"status","aria-live":"polite",children:[(0,n.jsx)("span",{className:"acct-dot","aria-hidden":"true"}),v(e.sync,!0),t.quarantined>0?(0,n.jsxs)("button",{type:"button",className:"acct-bar-x",style:{marginInlineStart:"8px"},onClick:()=>{try{e.sync.discardQuarantined()}catch(_){}},children:["امسح ",t.quarantined," تعديل مش بيتحفظ"]}):null]})}function M({go:o}){let e=i(),[t,r]=d.default.useState(()=>{try{return window.localStorage.getItem(y)==="1"||window.localStorage.getItem(l)==="1"}catch{return!1}});if(!e)return null;let{auth:a,sync:s}=e;return a.user?(0,n.jsx)(g,{className:"acct-save-home"}):!s.configured||t||m(e.state)?null:(0,n.jsx)(b,{onShown:()=>{try{window.localStorage.setItem(l,"1")}catch{}},go:o,hide:()=>{r(!0);try{window.localStorage.setItem(y,"1"),window.localStorage.setItem(l,"1")}catch{}}})}function b({onShown:o,go:e,hide:t}){return d.default.useEffect(()=>{o()},[]),(0,n.jsxs)("div",{className:"acct-bar",children:[(0,n.jsx)("p",{className:"acct-bar-text",children:"Your progress is on this phone only. An account keeps it on your other devices too."}),(0,n.jsxs)("span",{className:"acct-bar-btns",children:[(0,n.jsx)("button",{type:"button",className:"acct-bar-go",onClick:()=>e("/account"),children:"Make an account"}),(0,n.jsx)("button",{type:"button",className:"acct-bar-x",onClick:t,"aria-label":"Dismiss",children:"\xD7"})]})]})}function C({go:o}){let e=i();if(!e||!e.sync.configured)return null;let t=!!e.auth.user;return(0,n.jsxs)(n.Fragment,{children:[(0,n.jsx)(g,{}),(0,n.jsx)("div",{className:"row-btns",children:(0,n.jsx)(h,{variant:"secondary",onClick:()=>o("/account"),children:t?"Your account":"Make an account (optional)"})}),!t&&(0,n.jsx)("p",{className:"note",children:"Not needed to study here. An account keeps your progress on your other devices; without one, the backup file below is the way to move it."})]})}export{S as a,i as b,g as c,M as d,C as e};
;(function(){try{var S=window.Storage;if(!S||!S.prototype||S.prototype.__erd313)return;var P=S.prototype;P.__erd313=1;var o=P.setItem;P.setItem=function(k,v){try{return o.call(this,k,v)}catch(err){window.__erd313StorageFailed=!0;try{window.dispatchEvent(new Event("erd313-storage-failed"))}catch(e2){}throw err}}}catch(e){}})();

/* build 694: three ways the site lost a student's progress without saying anything.
   1. storage full - the store's in-memory fallback raised nothing, and the only warning the site
      has rendered itself for signed-in students, so a signed-out student's answers vanished with
      the tab in silence.
   2. the saved blob could not be read - the site already had the sentence for it and never drew it.
   3. the phone had progress under another account - it was moved to erd313.cache.<owner> and the
      student was told nothing outside the account page.
   This draws one notice, in the site's own words, for whichever of the three is true. It is a
   fixed card over the page so it is seen on the question screen, not only on home. */
(function () {
  if (window.__erdProgressNotice) return;
  window.__erdProgressNotice = 1;

  var COPY = {
    storage: {
      en: 'This phone is not saving your progress. The answer you just gave is in this tab only and will be gone when you close it. Free up space, leave private mode, or sign in so your progress is kept on your account.',
      ar: 'مش قادرين نحفظ على الجهاز ده: المساحة مليانة أو التخزين مقفول. اللي بتعمله دلوقتي هيتضيع لو قفلت التاب. افتح الموقع في تاب عادي أو سجّل الدخول عشان يتنحفظ في حسابك.'
    },
    corrupt: {
      en: 'The progress saved in this browser could not be read on this visit, so it started from zero. A copy of what was there is kept in this browser, and any file you downloaded from My progress still works: load it back there.',
      ar: 'تقدّمك المحفوظ على الجهاز ده مقدرناش نقراه المرة دي، فبدأنا من الأول. نسخة من اللي كان موجود محفوظة على الجهاز، وأي ملف نزّلته من صفحة «تقدّمي» لسه شغال.'
    },
    account: {
      en: 'This phone already had progress saved under a different account. It is still in this browser and has not been deleted, but it is not the progress on screen now. Sign back in to that account to bring it back.',
      ar: 'الجهاز ده كان فيه تقدّم محفوظ لحساب تاني. لسه موجود في المتصفح ومحدش مسحه، بس اللي بتشوفه دلوقتي مش هو. سجّل الدخول بالحساب التاني ويرجع.'
    }
  };

  function ls() { try { return window.localStorage } catch (e) { return null } }
  function read(k) { var s = ls(); try { return s ? s.getItem(k) : null } catch (e) { return null } }
  function seen(kind, sig) { return read('erd313.notice.' + kind) === sig }
  function mark(kind, sig) { var s = ls(); try { if (s) s.setItem('erd313.notice.' + kind, sig) } catch (e) {} }

  function card(kind) {
    var old = document.getElementById('erd-progress-notice');
    if (old && old.parentNode) old.parentNode.removeChild(old);
    var c = COPY[kind];
    if (!c || !document.body) return;
    var box = document.createElement('div');
    box.id = 'erd-progress-notice';
    box.setAttribute('role', 'alert');
    box.setAttribute('data-kind', kind);
    box.style.cssText = 'position:fixed;left:10px;right:10px;bottom:12px;z-index:2147482500;max-width:560px;' +
      'margin:0 auto;padding:14px 40px 14px 16px;border-radius:14px;background:#2a2118;color:#f5efe8;' +
      'font:400 13.5px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;box-shadow:0 8px 28px rgba(0,0,0,.32)';
    var en = document.createElement('p');
    en.style.cssText = 'margin:0 0 8px';
    en.textContent = c.en;
    var ar = document.createElement('p');
    ar.setAttribute('dir', 'rtl');
    ar.setAttribute('lang', 'ar');
    ar.style.cssText = 'margin:0;font-size:13px;line-height:1.6;opacity:.9';
    ar.textContent = c.ar;
    var x = document.createElement('button');
    x.type = 'button';
    x.setAttribute('aria-label', 'Dismiss');
    x.textContent = '\u00d7';
    x.style.cssText = 'position:absolute;top:6px;right:8px;width:32px;height:32px;border:0;background:transparent;' +
      'color:#f5efe8;font-size:20px;line-height:1;cursor:pointer';
    x.addEventListener('click', function () {
      box.remove();
      try { window.sessionStorage.setItem('erd313.notice.dismissed.' + kind, '1') } catch (e) {}
    });
    box.appendChild(en);
    box.appendChild(ar);
    box.appendChild(x);
    document.body.appendChild(box);
  }

  function dismissed(kind) {
    try { return window.sessionStorage.getItem('erd313.notice.dismissed.' + kind) === '1' } catch (e) { return false }
  }

  function check() {
    var s = ls();
    if (!s) return;
    if (window.__erd313StorageFailed) {
      if (!dismissed('storage')) card('storage');
      return;
    }
    var corrupt = read('erd313.v2~corrupt');
    if (corrupt) {
      var sig = 'v' + corrupt.length;
      if (!seen('corrupt', sig) && !dismissed('corrupt')) { card('corrupt'); mark('corrupt', sig); return }
    }
    var moved = window.__erd313ProgressMoved;
    var aside = moved && moved.from ? String(moved.from) : null;
    if (!aside) {
      try {
        for (var i = 0; i < s.length; i += 1) {
          var k = s.key(i);
          if (k && k.indexOf('erd313.cache.') === 0 && s.getItem(k)) { aside = k.slice('erd313.cache.'.length); break }
        }
      } catch (e) {}
    }
    if (aside) {
      var owner = read('erd313.v2.owner');
      if (String(owner || '') === String(aside)) return;
      var asig = 'm:' + aside;
      if (!seen('account', asig) && !dismissed('account')) { card('account'); mark('account', asig) }
    }
  }

  window.addEventListener('erd313-storage-failed', function () { check() });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(check, 600) });
  else setTimeout(check, 600);
  setTimeout(check, 2500);
  setTimeout(check, 6000);
})();
