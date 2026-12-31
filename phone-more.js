/* A phone control for the lecture-level actions.
 *
 * On a 390 px screen the lecture screen stacked a search field, a quick-exam button, a listen
 * button and the focus clock between the tabs and the tab's own content, which is where the
 * question should be. None of them are deleted: one control in the header line shows and hides
 * them, and the student's own content starts directly under the tabs.
 *
 * The nodes are never moved - only their visibility changes - so nothing here can disturb the
 * framework that renders them. The button lives outside that tree for the same reason, and a
 * MutationObserver puts it back if a re-render drops it.
 */
(function () {
  'use strict';
  if (window.__lecMore) return;
  window.__lecMore = true;

  var PHONE = '(max-width: 480px)';
  var OPEN = 'lec-more-open';

  function onLecture() {
    return !!document.querySelector('.lec-head');
  }

  function button() {
    var b = document.getElementById('lec-more-btn');
    if (b) return b;
    b = document.createElement('button');
    b.id = 'lec-more-btn';
    b.type = 'button';
    b.className = 'lec-more-btn';
    b.setAttribute('aria-expanded', 'false');
    b.innerHTML = '<span aria-hidden="true">⋯</span><span class="lec-more-label">المزيد · more</span>';
    b.addEventListener('click', function () {
      var open = document.body.classList.toggle(OPEN);
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
      b.querySelector('.lec-more-label').textContent = open ? 'أقل · less' : 'المزيد · more';
    });
    document.body.appendChild(b);
    return b;
  }

  function sync() {
    var b = button();
    var show = window.matchMedia(PHONE).matches && onLecture();
    b.style.display = show ? '' : 'none';
    document.body.classList.toggle('lec-more-ready', show);
    if (!show && document.body.classList.contains(OPEN)) {
      document.body.classList.remove(OPEN);
      b.setAttribute('aria-expanded', 'false');
      b.querySelector('.lec-more-label').textContent = 'المزيد · more';
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', sync);
  } else {
    sync();
  }
  window.addEventListener('resize', sync);

  /* build 688: the walk through the explanation stopped at the end of every section - the audio
     ended, the overlay moved to the next slide, and the player stayed paused, so a student who
     put the phone down heard one section and then silence for the rest of the lecture. On the
     audio's own 'ended' event (captured at the document, because it does not bubble) the walk
     moves to the next section and starts it, exactly as if the student had pressed Next and
     play. Nothing here touches the component's own state. */
  document.addEventListener('ended', function (e) {
    var a = e.target;
    if (!a || a.tagName !== 'AUDIO' || !document.querySelector('.walk')) return;
    var bar = document.querySelector('.walk-bar');
    if (!bar) return;
    var btns = bar.querySelectorAll('.walk-btn');
    var next = btns[btns.length - 1];
    if (!next || next.disabled) return;
    next.click();
    setTimeout(function () {
      var after = document.querySelectorAll('.walk-bar .walk-btn');
      var play = after[1];
      if (play && /\u25b6/.test(play.textContent)) play.click();
    }, 400);
  }, true);

  /* build 688: the pill is fixed over the top-right of the screen, so the end of every line that
     passed under it was covered. It now goes away while the page is being scrolled down and
     comes back the moment the student scrolls up. */
  var lastY = window.pageYOffset || 0;
  var ticking = false;
  window.addEventListener('scroll', function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      var y = window.pageYOffset || 0;
      if (y > lastY + 8) document.body.classList.add('lec-more-hide');
      else if (y < lastY - 8) document.body.classList.remove('lec-more-hide');
      lastY = y;
    });
  }, { passive: true });
  var queued = false;
  new MutationObserver(function () {
    if (queued || !window.matchMedia(PHONE).matches) return;
    queued = true;
    requestAnimationFrame(function () { queued = false; sync(); });
  }).observe(document.body, { childList: true, subtree: true });
})();
