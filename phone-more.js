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
    b.setAttribute('aria-controls', 'lec-tools-region');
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
  var queued = false;
  new MutationObserver(function () {
    if (queued || !window.matchMedia(PHONE).matches) return;
    queued = true;
    requestAnimationFrame(function () { queued = false; sync(); });
  }).observe(document.body, { childList: true, subtree: true });
})();
