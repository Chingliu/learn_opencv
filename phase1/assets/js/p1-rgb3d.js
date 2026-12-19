/* Phase 1 v2 — dependency-free RGB colour cube (Canvas 2D projection). */
(function () {
  'use strict';
  function mount() {
    var canvas = document.getElementById('rgb3d');
    if (!canvas) return;
    var ctx = canvas.getContext('2d');
    var W = 420, H = 340, DPR = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = W * DPR; canvas.height = H * DPR; ctx.scale(DPR, DPR);
    var yaw = -0.62, pitch = 0.42, dist = 3.4, zoom = 1, auto = true, visible = true, drag = null, raf = null;
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce) auto = false;

    function rot(p) {
      var cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
      var x = p[0] * cy + p[2] * sy, z = -p[0] * sy + p[2] * cy;
      var y = p[1] * cp - z * sp, z2 = p[1] * sp + z * cp;
      return [x, y, z2];
    }
    function proj(p) {
      var r = rot(p), z = r[2] + dist;
      var f = 2.35 * zoom * Math.min(W, H) / 2 / Math.max(0.3, z);
      return [W / 2 + r[0] * f, H / 2 + r[1] * f, z];
    }
    function line(a, b, color, width) {
      var pa = proj(a), pb = proj(b);
      ctx.strokeStyle = color; ctx.lineWidth = width || 1;
      ctx.beginPath(); ctx.moveTo(pa[0], pa[1]); ctx.lineTo(pb[0], pb[1]); ctx.stroke();
    }
    function draw() {
      ctx.clearRect(0, 0, W, H);
      var g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#101c30'); g.addColorStop(1, '#0a1220');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      // cube edges
      var corners = [];
      for (var i = 0; i < 8; i++) corners.push([(i & 1) ? 1 : -1, (i & 2) ? 1 : -1, (i & 4) ? 1 : -1]);
      for (var a = 0; a < 8; a++) for (var b = a + 1; b < 8; b++) {
        var diff = 0; for (var k = 0; k < 3; k++) if (corners[a][k] !== corners[b][k]) diff++;
        if (diff === 1) line(corners[a], corners[b], '#ffffff33', 1);
      }
      // axes from black corner
      line([-1, -1, -1], [1, -1, -1], '#ff6b6b', 2);
      line([-1, -1, -1], [-1, 1, -1], '#6bdc8a', 2);
      line([-1, -1, -1], [-1, -1, 1], '#6aa9ff', 2);
      // points
      var N = 9, pts = [];
      for (var r = 0; r < N; r++) for (var gg = 0; gg < N; gg++) for (var bb = 0; bb < N; bb++) {
        var p = [r / (N - 1) * 2 - 1, gg / (N - 1) * 2 - 1, bb / (N - 1) * 2 - 1];
        var q = proj(p); pts.push({ x: q[0], y: q[1], z: q[2], c: 'rgb(' + Math.round(r / (N - 1) * 255) + ',' + Math.round(gg / (N - 1) * 255) + ',' + Math.round(bb / (N - 1) * 255) + ')' });
      }
      pts.sort(function (p, q) { return q.z - p.z; });
      pts.forEach(function (p) { ctx.fillStyle = p.c; ctx.globalAlpha = 0.9; ctx.beginPath(); ctx.arc(p.x, p.y, 2.2, 0, Math.PI * 2); ctx.fill(); });
      ctx.globalAlpha = 1;
      // selected marker
      var sel = (window.P1 && P1.state && P1.state.selectedRGB) || [200, 90, 40];
      var mp = proj([sel[0] / 127.5 - 1, sel[1] / 127.5 - 1, sel[2] / 127.5 - 1]);
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(mp[0], mp[1], 7, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = 'rgb(' + sel.join(',') + ')'; ctx.beginPath(); ctx.arc(mp[0], mp[1], 4, 0, Math.PI * 2); ctx.fill();
      // labels
      ctx.font = '12px system-ui,sans-serif'; ctx.fillStyle = '#ff9b9b'; ctx.fillText('R →', proj([1.16, -1, -1])[0] - 4, proj([1.16, -1, -1])[1] + 4);
      ctx.fillStyle = '#9cf0b4'; ctx.fillText('G ↑', proj([-1, 1.18, -1])[0] - 10, proj([-1, 1.18, -1])[1]);
      ctx.fillStyle = '#9cc4ff'; ctx.fillText('B', proj([-1, -1, 1.2])[0] - 4, proj([-1, -1, 1.2])[1] + 4);
      ctx.fillStyle = '#cbd8ea'; ctx.font = '12px system-ui,sans-serif';
      ctx.fillText('拖动旋转 · 滚轮缩放 · 白圈 = 当前选中像素', 12, H - 12);
      ctx.fillStyle = 'rgb(' + sel.join(',') + ')'; ctx.fillRect(W - 122, 12, 18, 18);
      ctx.strokeStyle = '#ffffff88'; ctx.strokeRect(W - 122.5, 11.5, 19, 19);
      ctx.fillStyle = '#eaf1ff'; ctx.fillText('RGB(' + sel.join(',') + ')', W - 98, 26);
    }
    function tick() {
      if (!auto || !visible || drag || reduce) { raf = null; return; }
      yaw += 0.0045; draw(); raf = requestAnimationFrame(tick);
    }
    function start() { if (!raf && auto && visible && !reduce) raf = requestAnimationFrame(tick); }
    canvas.addEventListener('pointerdown', function (e) { drag = { x: e.clientX, y: e.clientY, yaw: yaw, pitch: pitch }; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener('pointermove', function (e) {
      if (!drag) return;
      yaw = drag.yaw + (e.clientX - drag.x) * 0.008;
      pitch = Math.max(-1.35, Math.min(1.35, drag.pitch + (e.clientY - drag.y) * 0.008));
      draw();
    });
    function end() { drag = null; start(); }
    canvas.addEventListener('pointerup', end); canvas.addEventListener('pointercancel', end);
    canvas.addEventListener('wheel', function (e) { e.preventDefault(); zoom = Math.max(0.6, Math.min(1.8, zoom * (e.deltaY > 0 ? 0.92 : 1.08))); draw(); }, { passive: false });
    var reset = document.getElementById('rgb3dReset');
    if (reset) reset.addEventListener('click', function () { yaw = -0.62; pitch = 0.42; zoom = 1; draw(); });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (en) { visible = en[0].isIntersecting; if (visible) start(); }, { threshold: 0.05 }).observe(canvas);
    }
    document.addEventListener('visibilitychange', function () { if (document.hidden) { visible = false; } else { visible = true; start(); } });
    window.P1 = window.P1 || {};
    window.P1.rgb3d = { draw: draw, setMarker: function (rgb) { window.P1.state.selectedRGB = rgb; draw(); } };
    draw(); start();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
})();
