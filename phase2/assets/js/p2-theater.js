/* Phase 2 v2 — task theater (step player, captions, wipe compare, code sync). */
(function () {
  'use strict';
  function qs(sel, root) { return (root || document).querySelector(sel); }
  function qsa(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  function mountTheater(root) {
    var steps = qsa('.p2-step', root);
    if (!steps.length) return;
    var stage = qs('[data-stage]', root);
    var frame = qs('[data-frame]', stage);
    var before = qs('[data-before]', stage);
    var anno = qs('[data-anno]', stage);
    var cap = qs('[data-caption]', root);
    var playBtn = qs('[data-play]', root);
    var prevBtn = qs('[data-prev]', root);
    var nextBtn = qs('[data-next]', root);
    var wipeBtn = qs('[data-wipe]', root);
    var progress = qs('[data-progress]', root);
    var count = qs('[data-count]', root);
    var status = qs('[data-status]', root);
    var codeLines = qsa('.p2-code-line', root);
    var idx = 0, playing = false, timer = null, DURATION = 3800;

    function readStep(i) {
      var el = steps[i];
      return {
        img: el.getAttribute('data-img'),
        tag: el.getAttribute('data-tag') || '',
        label: el.getAttribute('data-label') || '',
        see: el.getAttribute('data-see') || '',
        what: el.getAttribute('data-what') || '',
        why: el.getAttribute('data-why') || '',
        risk: el.getAttribute('data-risk') || '',
        anno: el.getAttribute('data-anno') || ''
      };
    }

    function applyCaption(d) {
      qs('[data-c-tag]', cap).textContent = d.tag;
      qs('[data-c-title]', cap).textContent = d.label;
      qs('[data-c-see]', cap).textContent = d.see;
      qs('[data-c-what]', cap).textContent = d.what;
      qs('[data-c-why]', cap).textContent = d.why;
      qs('[data-c-risk]', cap).textContent = d.risk;
    }

    function applyAnno(raw) {
      if (!raw) { anno.classList.remove('is-on'); return; }
      var a;
      try { a = JSON.parse(raw); } catch (e) { anno.classList.remove('is-on'); return; }
      anno.style.left = a.x + '%'; anno.style.top = a.y + '%';
      anno.style.width = a.w + '%'; anno.style.height = a.h + '%';
      anno.setAttribute('data-label', a.label || '');
      anno.classList.add('is-on');
    }

    function applyCode(i) {
      codeLines.forEach(function (line) {
        var s = line.getAttribute('data-step');
        var on = s === String(i) || (s && s.split(',').indexOf(String(i)) >= 0);
        line.classList.toggle('is-active', on);
        line.classList.toggle('is-dim', s && !on && s !== 'all');
      });
    }

    function setWipe(pct) {
      pct = Math.max(2, Math.min(98, pct));
      stage.style.setProperty('--wipe', pct + '%');
    }

    function show(i, keepPlay) {
      idx = Math.max(0, Math.min(steps.length - 1, i));
      var d = readStep(idx);
      steps.forEach(function (el, k) {
        el.setAttribute('aria-selected', k === idx ? 'true' : 'false');
        el.tabIndex = k === idx ? 0 : -1;
      });
      var box = steps[idx].parentNode;
      if (box && box.scrollTo) box.scrollTo({ left: Math.max(0, steps[idx].offsetLeft - box.clientWidth / 2 + steps[idx].clientWidth / 2), behavior: 'smooth' });
      // current frame with soft fade
      frame.classList.add('is-fading');
      var loader = new Image();
      loader.onload = function () {
        frame.src = d.img;
        requestAnimationFrame(function () { frame.classList.remove('is-fading'); });
      };
      loader.onerror = function () { frame.src = d.img; frame.classList.remove('is-fading'); };
      loader.src = d.img;
      before.src = idx > 0 ? readStep(idx - 1).img : d.img;
      before.alt = '';
      applyCaption(d);
      applyAnno(d.anno);
      applyCode(idx);
      count.textContent = (idx + 1) + ' / ' + steps.length;
      progress.style.width = ((idx + 1) / steps.length * 100) + '%';
      status.textContent = '第 ' + (idx + 1) + ' 步 / 共 ' + steps.length + ' 步：' + d.label + (idx === steps.length - 1 ? ' —— 处理完成' : '');
      if (wipeBtn) wipeBtn.textContent = stage.classList.contains('is-wipe') ? '关闭卷帘' : '卷帘对比';
      if (playing && idx === steps.length - 1) pause();
    }

    function schedule() {
      clearTimeout(timer);
      if (!playing) return;
      timer = setTimeout(function () {
        if (!playing) return;
        if (idx >= steps.length - 1) { pause(); return; }
        show(idx + 1, true);
        schedule();
      }, DURATION);
    }

    function play() {
      if (playing) return;
      if (idx >= steps.length - 1) show(0);
      playing = true;
      playBtn.textContent = '⏸ 暂停';
      playBtn.setAttribute('aria-pressed', 'true');
      schedule();
    }

    function pause() {
      playing = false;
      clearTimeout(timer);
      playBtn.textContent = '▶ 播放';
      playBtn.setAttribute('aria-pressed', 'false');
    }

    function go(delta) {
      pause();
      show(idx + delta);
    }

    steps.forEach(function (el, k) {
      el.addEventListener('click', function () { pause(); show(k); });
    });
    prevBtn.addEventListener('click', function () { go(-1); });
    nextBtn.addEventListener('click', function () { go(1); });
    playBtn.addEventListener('click', function () { playing ? pause() : play(); });

    if (wipeBtn) {
      wipeBtn.addEventListener('click', function () {
        var on = stage.classList.toggle('is-wipe');
        wipeBtn.textContent = on ? '关闭卷帘' : '卷帘对比';
        if (on) setWipe(50);
      });
    }
    stage.addEventListener('pointerdown', function (e) {
      if (!stage.classList.contains('is-wipe')) return;
      stage.setPointerCapture(e.pointerId);
      var rect = stage.getBoundingClientRect();
      function move(ev) { setWipe((ev.clientX - rect.left) / rect.width * 100); }
      function up() { stage.removeEventListener('pointermove', move); stage.removeEventListener('pointerup', up); }
      move(e);
      stage.addEventListener('pointermove', move);
      stage.addEventListener('pointerup', up);
    });

    root.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
      else if (e.key === 'Home') { e.preventDefault(); pause(); show(0); }
      else if (e.key === 'End') { e.preventDefault(); pause(); show(steps.length - 1); }
    });

    document.addEventListener('visibilitychange', function () { if (document.hidden) pause(); });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (!en.isIntersecting) pause(); });
      }, { threshold: 0.15 }).observe(root);
    }

    show(0);
    return { play: play, pause: pause, show: show };
  }

  function mountDecision(root) {
    var opts = qsa('.p2-opt', root);
    if (!opts.length) return;
    var img = qs('[data-verdict-img]', root);
    var title = qs('[data-verdict-title]', root);
    var text = qs('[data-verdict-text]', root);
    function pick(el) {
      opts.forEach(function (o) { o.classList.toggle('is-active', o === el); o.setAttribute('aria-pressed', o === el ? 'true' : 'false'); });
      img.src = el.getAttribute('data-img'); img.alt = el.getAttribute('data-alt') || '';
      title.textContent = el.getAttribute('data-title');
      text.textContent = el.getAttribute('data-verdict');
    }
    opts.forEach(function (el) { el.addEventListener('click', function () { pick(el); }); });
    var def = opts.filter(function (o) { return o.getAttribute('data-default') === '1'; })[0] || opts[0];
    pick(def);
  }

  function init() {
    qsa('[data-theater]').forEach(function (root) {
      var api = mountTheater(root);
      var heroPlay = qs('[data-play-task]');
      if (heroPlay && api) {
        heroPlay.addEventListener('click', function () {
          root.scrollIntoView({ behavior: 'smooth', block: 'start' });
          setTimeout(function () { api.play(); }, 420);
        });
      }
    });
    qsa('[data-decision]').forEach(mountDecision);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
