/* Phase 1 v2 — shared helpers, sample image cache, TOC & quiz behavior. */
(function () {
  'use strict';
  var samplePromise = null;
  function getSample() {
    if (samplePromise) return samplePromise;
    samplePromise = new Promise(function (resolve, reject) {
      var im = new Image();
      im.onload = function () { resolve(im); };
      im.onerror = function () { reject(new Error('样例图加载失败')); };
      im.src = (window.P1_DATA && window.P1_DATA.sample320) || 'assets/img/sample-320.jpg';
    });
    return samplePromise;
  }
  function canvasFromImage(img, w, h) {
    var c = document.createElement('canvas'); c.width = w; c.height = h;
    var ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(img, 0, 0, w, h);
    return { canvas: c, ctx: ctx, data: ctx.getImageData(0, 0, w, h).data };
  }
  function gray(r, g, b) { return Math.round(0.299 * r + 0.587 * g + 0.114 * b); }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function rgbToHsv(r, g, b) {
    r /= 255; g /= 255; b /= 255;
    var max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min, h = 0;
    if (d > 1e-6) {
      if (max === r) h = ((g - b) / d) % 6;
      else if (max === g) h = (b - r) / d + 2;
      else h = (r - g) / d + 4;
      h *= 60; if (h < 0) h += 360;
    }
    var s = max <= 0 ? 0 : d / max, v = max;
    return [Math.round(h / 2), Math.round(s * 255), Math.round(v * 255)]; // OpenCV 8U: H 0-179
  }
  function drawImageData(canvas, data, w, h) {
    canvas.width = w; canvas.height = h;
    var ctx = canvas.getContext('2d'), im = ctx.createImageData(w, h);
    im.data.set(data); ctx.putImageData(im, 0, 0);
  }

  function initQuiz() {
    document.querySelectorAll('.p1-quiz .q').forEach(function (q) {
      var fb = q.querySelector('.fb');
      q.querySelectorAll('button[data-correct]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var ok = btn.getAttribute('data-correct') === '1';
          q.querySelectorAll('button[data-correct]').forEach(function (b) { b.classList.remove('ok', 'bad'); });
          btn.classList.add(ok ? 'ok' : 'bad');
          if (fb) fb.textContent = btn.getAttribute('data-feedback') || (ok ? '回答正确。' : '再想想：看看上面的图和数值。');
        });
      });
    });
  }

  function initToc() {
    var d0 = document.querySelector('.p1-toc details');
    if (d0) d0.open = window.innerWidth > 1000;
    var links = Array.prototype.slice.call(document.querySelectorAll('.p1-toc a[href^="#"]'));
    if (!links.length) return;
    var map = {};
    links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var sections = Array.prototype.slice.call(document.querySelectorAll('main section[id]'));
    if ('IntersectionObserver' in window) {
      var obs = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (!en.isIntersecting) return;
          links.forEach(function (a) { a.classList.remove('is-active'); });
          var a = map[en.target.id]; if (a) a.classList.add('is-active');
        });
      }, { rootMargin: '-15% 0px -75% 0px', threshold: 0 });
      sections.forEach(function (s) { obs.observe(s); });
    }
    links.forEach(function (a) {
      a.addEventListener('click', function () {
        var d = a.closest('details'); if (d && window.innerWidth <= 1000) d.open = false;
      });
    });
  }

  window.P1 = {
    getSample: getSample, canvasFromImage: canvasFromImage, gray: gray, clamp: clamp,
    rgbToHsv: rgbToHsv, drawImageData: drawImageData,
    state: { selectedRGB: [200, 90, 40] }
  };
  function init() { initQuiz(); initToc(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
