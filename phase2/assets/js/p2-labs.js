/* Phase 2 v2 — mechanism labs. Each lab is independent and mounts on [data-lab]. */
(function () {
  'use strict';
  var CV = window.P2CV;
  function qs(s, r) { return (r || document).querySelector(s); }
  function loadImg(src) { return new Promise(function (res, rej) { var im = new Image(); im.onload = function () { res(im); }; im.onerror = rej; im.src = src; }); }
  function fmt(v, n) { return Number(v).toFixed(n == null ? 2 : n); }

  /* 01 histogram stretch on a real gray frame */
  function labHist(root) {
    var out = qs('#labHistImage', root), lo = qs('#labHistLow', root), hi = qs('#labHistHigh', root);
    var loO = qs('#labHistLowOut', root), hiO = qs('#labHistHighOut', root), st = qs('#labHistStatus', root);
    var W = 200, H = 150, src = null;
    function draw() {
      if (!src) return;
      var a = +lo.value, b = +hi.value; if (b <= a + 4) { b = a + 4; hi.value = b; }
      loO.textContent = a; hiO.textContent = b;
      var img = CV.gaussianBlur(src, W, H, 0.6); // tiny smooth so the strip is readable at 200px
      var outg = new Float32Array(W * H), histIn = new Float32Array(256), histOut = new Float32Array(256), i;
      for (i = 0; i < img.length; i++) {
        var v = Math.max(0, Math.min(255, (img[i] - a) * 255 / (b - a)));
        outg[i] = v; histIn[Math.round(img[i])]++; histOut[Math.round(v)]++;
      }
      var c = out.getContext('2d'); c.fillStyle = '#060c16'; c.fillRect(0, 0, out.width, out.height);
      function put(g, x0, y0, w, h) {
        var tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H;
        var tc = tmp.getContext('2d'), im = tc.createImageData(W, H);
        for (var k = 0; k < W * H; k++) { var q = k * 4, u = Math.round(g[k]); im.data[q] = im.data[q + 1] = im.data[q + 2] = u; im.data[q + 3] = 255; }
        tc.putImageData(im, 0, 0); c.imageSmoothingEnabled = true; c.drawImage(tmp, x0, y0, w, h);
      }
      put(img, 6, 6, W, H); put(outg, 214, 6, W, H);
      c.strokeStyle = '#31445f'; c.strokeRect(6, 6, W, H); c.strokeRect(214, 6, W, H);
      c.fillStyle = '#9aabc2'; c.font = '11px sans-serif';
      c.fillText('输入灰度（拉伸前）', 6, 172); c.fillText('拉伸后（映射到 0–255）', 214, 172);
      // histograms under each image
      function hist(h, x0, y0, w, hh, color) {
        var m = 1; for (var k = 0; k < 256; k++) if (h[k] > m) m = h[k];
        c.fillStyle = '#0b1627'; c.fillRect(x0, y0, w, hh); c.strokeStyle = '#263750'; c.strokeRect(x0, y0, w, hh);
        c.fillStyle = color;
        for (var k2 = 0; k2 < 256; k2++) { var bh = h[k2] / m * (hh - 4); if (bh > 0) c.fillRect(x0 + k2 * w / 256, y0 + hh - bh, Math.max(1, w / 256), bh); }
        c.fillStyle = '#9aabc2'; c.fillText('0', x0 + 2, y0 + hh + 11); c.fillText('255', x0 + w - 22, y0 + hh + 11);
      }
      hist(histIn, 6, 184, W, 58, '#78a9ff'); hist(histOut, 214, 184, W, 58, '#67d5d0');
      var dark = 0, bright = 0; for (i = 0; i < img.length; i++) { if (img[i] < 8) dark++; if (img[i] > 247) bright++; }
      st.textContent = '把 [' + a + ', ' + b + '] 映射到 [0,255]；区间外截断。原图已有 ' + dark + ' 个极暗像素和 ' + bright + ' 个极亮像素，增强无法恢复这些已丢失的细节。';
    }
    loadImg(window.P2_LAB_IMG.roomGray).then(function (im) {
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(im, 0, 0, W, H); src = CV.toGrayFromImageData(cx.getImageData(0, 0, W, H).data, W, H); draw();
    }).catch(function (e) { st.textContent = '实验加载失败：' + (e && e.message ? e.message : e); });
    lo.addEventListener('input', draw); hi.addEventListener('input', draw);
  }

  /* 02 3x3 kernel sweep animation */
  function labKernel(root) {
    var c = qs('#labKernel', root), method = qs('#labKernelMethod', root), btn = qs('#labKernelPlay', root), st = qs('#labKernelStatus', root);
    var N = 7, cell = 40, ox = 46, oy = 34, vals = [], timer = null, pos = 0, playing = false;
    for (var y = 0; y < N; y++) { vals.push([]); for (var x = 0; x < N; x++) vals[y].push(35 + ((x * 37 + y * 53 + x * y * 7) % 170)); }
    var wMean = [1, 1, 1, 1, 1, 1, 1, 1, 1], wGauss = [1, 2, 1, 2, 4, 2, 1, 2, 1];
    function positions() { var arr = []; for (var yy = 1; yy < N - 1; yy++) for (var xx = 1; xx < N - 1; xx++) arr.push([xx, yy]); return arr; }
    var poss = positions();
    function compute(x, y) {
      var m = method.value, arr = [], i, j, k = 0, s = 0, wsum = 0, w;
      for (j = -1; j <= 1; j++) for (i = -1; i <= 1; i++) {
        var v = vals[y + j][x + i]; arr.push(v);
        if (m === 'mean') { s += v; wsum++; }
        else if (m === 'gauss') { w = wGauss[k]; s += v * w; wsum += w; }
        k++;
      }
      if (m === 'median') { var a = arr.slice().sort(function (p, q) { return p - q; }); return { v: a[4], arr: arr }; }
      return { v: Math.round(s / wsum), arr: arr };
    }
    function draw(active) {
      var ctx = c.getContext('2d'); ctx.fillStyle = '#060c16'; ctx.fillRect(0, 0, c.width, c.height);
      ctx.font = '12px sans-serif'; ctx.fillStyle = '#9aabc2';
      ctx.fillText('7×7 像素灰度网格：高亮 3×3 窗口滑过，中心像素被替换为计算结果', ox, 20);
      var p = active || poss[Math.min(pos, poss.length - 1)];
      for (var yy = 0; yy < N; yy++) for (var xx = 0; xx < N; xx++) {
        var v = vals[yy][xx], X = ox + xx * cell, Y = oy + yy * cell;
        var inside = p && Math.abs(xx - p[0]) <= 1 && Math.abs(yy - p[1]) <= 1;
        ctx.fillStyle = inside ? '#17364d' : '#0e1a2b'; ctx.fillRect(X, Y, cell - 2, cell - 2);
        ctx.strokeStyle = inside ? '#67d5d0' : '#22324a'; ctx.lineWidth = 1; ctx.strokeRect(X + .5, Y + .5, cell - 3, cell - 3);
        ctx.fillStyle = inside ? '#edf3fc' : '#8fa3bd'; ctx.font = '13px ui-monospace,Consolas,monospace'; ctx.textAlign = 'center';
        ctx.fillText(String(v), X + cell / 2 - 1, Y + cell / 2 + 5);
      }
      ctx.textAlign = 'left'; ctx.fillStyle = '#67d5d0'; ctx.font = '13px sans-serif';
      if (p) {
        var r = compute(p[0], p[1]);
        ctx.strokeStyle = '#f1c477'; ctx.lineWidth = 2; ctx.strokeRect(ox + (p[0] - 1) * cell - 2, oy + (p[1] - 1) * cell - 2, cell * 3, cell * 3);
        ctx.fillStyle = '#edf3fc'; ctx.font = '13px sans-serif';
        var lines = ['方法：' + method.options[method.selectedIndex].text, '窗口 9 个值：' + r.arr.join(', '), '中心像素 ' + vals[p[1]][p[0]] + '  → 输出 ' + r.v];
        lines.forEach(function (t, k) { ctx.fillText(t, 360, 70 + k * 26); });
        ctx.fillStyle = '#9aabc2'; ctx.font = '12px sans-serif';
        ctx.fillText(method.value === 'median' ? '排序后取第 5 个值（中位数）' : (method.value === 'gauss' ? '权重 1-2-1 / 2-4-2 / 1-2-1，加权平均后取整' : '9 个值求和再除以 9'), 360, 160);
      }
    }
    function stop() { playing = false; clearTimeout(timer); btn.textContent = '▶ 播放核滑动'; }
    function step() {
      if (!playing) return;
      if (pos >= poss.length) { stop(); st.textContent = '滑动结束：3×3 窗口依次算出每个内部像素的新值。'; draw(poss[poss.length - 1]); return; }
      draw(poss[pos]);
      var p = poss[pos]; st.textContent = '窗口中心 (' + p[0] + ',' + p[1] + ')，当前方法：' + method.options[method.selectedIndex].text;
      pos++; timer = setTimeout(step, 380);
    }
    btn.addEventListener('click', function () {
      if (playing) { stop(); return; }
      pos = 0; playing = true; btn.textContent = '⏸ 暂停'; step();
    });
    method.addEventListener('change', function () { stop(); pos = 0; draw(poss[0]); st.textContent = '已切换方法，点击“播放核滑动”观察同一个 3×3 窗口如何计算。'; });
    draw(poss[0]); st.textContent = '点击“播放核滑动”，观察窗口中心像素如何被 9 个邻域值替换。';
  }

  /* 03 1D profile + derivatives */
  function labProfile(root) {
    var c = qs('#labProfile', root), blur = qs('#labProfileBlur', root), noise = qs('#labProfileNoise', root);
    var bO = qs('#labProfileBlurOut', root), nO = qs('#labProfileNoiseOut', root), st = qs('#labProfileStatus', root);
    function rnd(seed) { var s = seed; return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
    function draw() {
      var sig = +blur.value, ns = +noise.value; bO.textContent = sig; nO.textContent = ns;
      var n = 180, g = new Float32Array(n), d1 = new Float32Array(n), d2 = new Float32Array(n), i, r = rnd(7);
      for (i = 0; i < n; i++) {
        var x = (i - 80) / (sig * 4), edge = 40 + 175 / (1 + Math.exp(-x));
        g[i] = Math.max(0, Math.min(255, edge + (r() - .5) * 2 * ns));
      }
      for (i = 1; i < n - 1; i++) { d1[i] = (g[i + 1] - g[i - 1]) / 2; d2[i] = g[i + 1] - 2 * g[i] + g[i - 1]; }
      var ctx = c.getContext('2d'); ctx.fillStyle = '#060c16'; ctx.fillRect(0, 0, c.width, c.height);
      var lanes = [
        { name: '灰度剖面', arr: g, min: 0, max: 255, col: '#edf3fc' },
        { name: '一阶导数（变化快慢）', arr: d1, min: -60, max: 60, col: '#78a9ff' },
        { name: '二阶导数（变化率的变化）', arr: d2, min: -40, max: 40, col: '#f1c477' }
      ];
      lanes.forEach(function (L, k) {
        var y0 = 14 + k * 94, hh = 72, x0 = 24, ww = c.width - 48;
        ctx.fillStyle = '#0b1627'; ctx.fillRect(x0, y0, ww, hh); ctx.strokeStyle = '#263750'; ctx.strokeRect(x0, y0, ww, hh);
        ctx.fillStyle = '#9aabc2'; ctx.font = '11px sans-serif'; ctx.fillText(L.name, x0 + 6, y0 - 3);
        ctx.strokeStyle = '#22324a'; ctx.beginPath(); ctx.moveTo(x0, y0 + hh / 2); ctx.lineTo(x0 + ww, y0 + hh / 2); ctx.stroke();
        ctx.strokeStyle = L.col; ctx.lineWidth = 1.6; ctx.beginPath();
        for (i = 0; i < n; i++) {
          var v = Math.max(L.min, Math.min(L.max, L.arr[i])), yy = y0 + hh - (v - L.min) / (L.max - L.min) * hh;
          var xx = x0 + i / (n - 1) * ww; if (i === 0) ctx.moveTo(xx, yy); else ctx.lineTo(xx, yy);
        }
        ctx.stroke();
      });
      var peak = 0, pv = 0; for (i = 1; i < n - 1; i++) if (Math.abs(d1[i]) > pv) { pv = Math.abs(d1[i]); peak = i; }
      st.textContent = '边缘在 x≈80：一阶导数在边缘处出现一个峰（定位边缘）；二阶导数在边缘两侧出现正负双峰（对噪声更敏感）。当前噪声强度 ' + ns + '，可观察二阶导数先被噪声淹没。';
    }
    blur.addEventListener('input', draw); noise.addEventListener('input', draw); draw();
  }

  /* 04 threshold lab on the contract gray frame */
  function labThreshold(root) {
    var c = qs('#labThreshold', root), method = qs('#labThresholdMethod', root), t = qs('#labThresholdValue', root);
    var tO = qs('#labThresholdOut', root), st = qs('#labThresholdStatus', root), W = 320, H = 240, gray = null;
    function draw() {
      if (!gray) return;
      var m = method.value, mask, label = '', val = +t.value; tO.textContent = val;
      t.disabled = m !== 'fixed';
      if (m === 'fixed') { mask = CV.threshold(gray, val, true); label = '固定阈值 T=' + val; }
      else if (m === 'otsu') { var ot = CV.otsu(gray); mask = CV.threshold(gray, ot, true); label = 'Otsu 自动阈值 T=' + ot; }
      else { mask = CV.adaptiveThreshold(gray, W, H, 25, 10, true); label = '自适应阈值 blockSize=25, C=10'; }
      var ctx = c.getContext('2d'); ctx.fillStyle = '#060c16'; ctx.fillRect(0, 0, c.width, c.height);
      var tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H; var tc = tmp.getContext('2d'), im = tc.createImageData(W, H);
      for (var i = 0; i < W * H; i++) { var p = i * 4, v = Math.round(gray[i]); im.data[p] = im.data[p + 1] = im.data[p + 2] = v; im.data[p + 3] = 255; }
      tc.putImageData(im, 0, 0); ctx.drawImage(tmp, 8, 12, W, H);
      var tmp2 = document.createElement('canvas'); tmp2.width = W; tmp2.height = H; var tc2 = tmp2.getContext('2d'), im2 = tc2.createImageData(W, H);
      for (var j = 0; j < W * H; j++) { var q = j * 4, on = mask[j] > 0; im2.data[q] = on ? 103 : 6; im2.data[q + 1] = on ? 213 : 12; im2.data[q + 2] = on ? 208 : 22; im2.data[q + 3] = 255; }
      tc2.putImageData(im2, 0, 0); ctx.drawImage(tmp2, 334, 12, W, H);
      ctx.strokeStyle = '#31445f'; ctx.strokeRect(8, 12, W, H); ctx.strokeRect(334, 12, W, H);
      ctx.fillStyle = '#9aabc2'; ctx.font = '12px sans-serif'; ctx.fillText('灰度输入（左亮右暗）', 8, 270); ctx.fillText(label, 334, 270);
      var white = 0; for (var k = 0; k < mask.length; k++) if (mask[k]) white++;
      st.textContent = label + '：白色前景占 ' + (white / mask.length * 100).toFixed(1) + '%。固定阈值/Otsu 会把右侧偏暗的整片背景判成前景，文字被吞掉；自适应阈值按局部邻域定门槛，右侧文字保留。';
    }
    loadImg(window.P2_LAB_IMG.textGray).then(function (im) {
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(im, 0, 0, W, H); gray = CV.toGrayFromImageData(cx.getImageData(0, 0, W, H).data, W, H); draw();
    }).catch(function (e) { st.textContent = '实验加载失败：' + (e && e.message ? e.message : e); });
    method.addEventListener('change', draw); t.addEventListener('input', draw);
  }

  /* 05 morphology lab on the binary mask */
  function labMorph(root) {
    var c = qs('#labMorph', root), op = qs('#labMorphOp', root), k = qs('#labMorphKernel', root), st = qs('#labMorphStatus', root);
    var W = 320, H = 200, mask = null;
    function draw() {
      if (!mask) return;
      var out = CV.morphology(mask, W, H, op.value, +k.value, 'ellipse');
      var ctx = c.getContext('2d'); ctx.fillStyle = '#060c16'; ctx.fillRect(0, 0, c.width, c.height);
      function put(m, x0, y0, col) {
        var tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H; var tc = tmp.getContext('2d'), im = tc.createImageData(W, H);
        for (var i = 0; i < W * H; i++) { var p = i * 4, on = m[i] > 0; im.data[p] = on ? col[0] : 6; im.data[p + 1] = on ? col[1] : 12; im.data[p + 2] = on ? col[2] : 22; im.data[p + 3] = 255; }
        tc.putImageData(im, 0, 0); ctx.drawImage(tmp, x0, y0, W, H);
      }
      put(mask, 8, 14, [180, 196, 220]); put(out, 334, 14, [103, 213, 208]);
      ctx.strokeStyle = '#31445f'; ctx.strokeRect(8, 14, W, H); ctx.strokeRect(334, 14, W, H);
      ctx.fillStyle = '#9aabc2'; ctx.font = '12px sans-serif'; ctx.fillText('输入二值掩膜', 8, 230); ctx.fillText(op.options[op.selectedIndex].text + '，核 ' + k.value + '×' + k.value, 334, 230);
      var b = CV.connectedComponents(mask, W, H, 8).count, a = CV.connectedComponents(out, W, H, 8).count;
      st.textContent = '连通域数量：' + b + ' → ' + a + '。开运算去小白点，闭运算填小黑孔/接窄缝；核大于目标尺度时会把细笔画和薄壁一起吃掉。';
    }
    loadImg(window.P2_LAB_IMG.mask).then(function (im) {
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(im, 0, 0, W, H); var g = CV.toGrayFromImageData(cx.getImageData(0, 0, W, H).data, W, H);
      mask = new Uint8Array(W * H); for (var i = 0; i < g.length; i++) mask[i] = g[i] > 127 ? 255 : 0; draw();
    }).catch(function (e) { st.textContent = '实验加载失败：' + (e && e.message ? e.message : e); });
    op.addEventListener('change', draw); k.addEventListener('change', draw);
  }

  /* 06 connected components label reveal */
  function labCC(root) {
    var c = qs('#labCC', root), conn = qs('#labCCConn', root), btn = qs('#labCCPlay', root), st = qs('#labCCStatus', root);
    var W = 320, H = 200, mask = null, timer = null, playing = false;
    var pal = [[120, 190, 255], [110, 230, 160], [255, 180, 110], [190, 140, 255], [255, 130, 180], [120, 220, 230], [240, 210, 120], [160, 200, 255], [200, 160, 120], [150, 150, 150]];
    function stop() { playing = false; clearTimeout(timer); btn.textContent = '▶ 播放标记'; }
    function render(cc, reveal) {
      var ctx = c.getContext('2d'); ctx.fillStyle = '#060c16'; ctx.fillRect(0, 0, c.width, c.height);
      var tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H; var tc = tmp.getContext('2d'), im = tc.createImageData(W, H), i;
      for (i = 0; i < W * H; i++) { var p = i * 4, on = mask[i] > 0; im.data[p] = on ? 180 : 6; im.data[p + 1] = on ? 196 : 12; im.data[p + 2] = on ? 220 : 22; im.data[p + 3] = 255; }
      tc.putImageData(im, 0, 0); ctx.drawImage(tmp, 8, 14, W, H);
      var tmp2 = document.createElement('canvas'); tmp2.width = W; tmp2.height = H; var tc2 = tmp2.getContext('2d'), im2 = tc2.createImageData(W, H);
      for (i = 0; i < W * H; i++) {
        var q = i * 4, l = cc.labels[i];
        if (l > 0 && l <= reveal) { var col = pal[(l - 1) % pal.length]; im2.data[q] = col[0]; im2.data[q + 1] = col[1]; im2.data[q + 2] = col[2]; im2.data[q + 3] = 255; }
        else { im2.data[q] = 6; im2.data[q + 1] = 12; im2.data[q + 2] = 22; im2.data[q + 3] = 255; }
      }
      tc2.putImageData(im2, 0, 0); ctx.drawImage(tmp2, 334, 14, W, H);
      ctx.strokeStyle = '#31445f'; ctx.strokeRect(8, 14, W, H); ctx.strokeRect(334, 14, W, H);
      ctx.fillStyle = '#9aabc2'; ctx.font = '12px sans-serif'; ctx.fillText('二值掩膜（含噪点）', 8, 230); ctx.fillText('连通域标记（' + conn.value + ' 连通，已标记 ' + Math.min(reveal, cc.count) + '/' + cc.count + '）', 334, 230);
    }
    function start() {
      if (!mask) return;
      var cc = CV.connectedComponents(mask, W, H, +conn.value), t = 0;
      stop(); playing = true; btn.textContent = '⏸ 暂停';
      function tick() {
        if (!playing) return;
        t++; render(cc, t);
        if (t >= cc.count) {
          var small = 0; for (var i = 1; i <= cc.count; i++) if (cc.stats[i].area < 400) small++;
          st.textContent = '共 ' + cc.count + ' 个连通域；其中 ' + small + ' 个面积 < 400 的小噪点会被面积筛选去掉。切换 4 连通可观察斜对角接触是否被算成同一组。';
          stop(); return;
        }
        timer = setTimeout(tick, 180);
      }
      tick();
    }
    loadImg(window.P2_LAB_IMG.parts).then(function (im) {
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(im, 0, 0, W, H); var g = CV.toGrayFromImageData(cx.getImageData(0, 0, W, H).data, W, H);
      mask = new Uint8Array(W * H); for (var i = 0; i < g.length; i++) mask[i] = g[i] > 127 ? 255 : 0;
      var cc = CV.connectedComponents(mask, W, H, 8); render(cc, cc.count);
      st.textContent = '当前 8 连通共 ' + cc.count + ' 个连通域；点击“播放标记”可重看标签从种子点向外扩散的过程。';
    }).catch(function (e) { st.textContent = '实验加载失败：' + (e && e.message ? e.message : e); });
    btn.addEventListener('click', function () { if (playing) stop(); else start(); });
    conn.addEventListener('change', function () {
      stop(); if (!mask) return;
      var cc = CV.connectedComponents(mask, W, H, +conn.value); render(cc, cc.count);
      st.textContent = conn.value + ' 连通：共 ' + cc.count + ' 个连通域。斜对角接触的两个像素在 8 连通下会合并，在 4 连通下不会。';
    });
  }

  /* 07 Hough accumulator vote animation */
  function labHough(root) {
    var c = qs('#labHough', root), thr = qs('#labHoughThreshold', root), btn = qs('#labHoughPlay', root), st = qs('#labHoughStatus', root);
    var thrO = qs('#labHoughThresholdOut', root);
    var IW = 260, IH = 220, AX = 300, AW = 360, AH = 240, R = Math.ceil(Math.sqrt(IW * IW + IH * IH));
    var pts = [], acc = new Float32Array(180 * (2 * R + 1)), timer = null, playing = false, revealed = 0;
    for (var k = 0; k < 16; k++) { var x = 30 + k * 12; pts.push([x, Math.round(0.62 * x + 32 + Math.sin(k * 1.7) * 2.5)]); }
    pts.push([60, 180], [200, 70], [120, 60]);
    function reset() { acc.fill(0); revealed = 0; }
    function draw() {
      var ctx = c.getContext('2d'); ctx.fillStyle = '#060c16'; ctx.fillRect(0, 0, c.width, c.height);
      ctx.fillStyle = '#0b1627'; ctx.fillRect(8, 14, IW, IH); ctx.strokeStyle = '#31445f'; ctx.strokeRect(8, 14, IW, IH);
      ctx.fillStyle = '#9aabc2'; ctx.font = '12px sans-serif'; ctx.fillText('图像空间：边缘点 (x,y)', 8, 10);
      for (var i = 0; i < pts.length; i++) {
        var on = i < revealed;
        ctx.fillStyle = on ? '#edf3fc' : '#33465f';
        ctx.beginPath(); ctx.arc(8 + pts[i][0], 14 + pts[i][1], on ? 3.2 : 2, 0, Math.PI * 2); ctx.fill();
      }
      // accumulator heat map
      var img = ctx.createImageData(AW, AH), maxv = 1;
      for (var j = 0; j < acc.length; j++) if (acc[j] > maxv) maxv = acc[j];
      for (var py = 0; py < AH; py++) for (var px = 0; px < AW; px++) {
        var th = Math.min(179, Math.floor(px / AW * 180)), rho = Math.floor(py / AH * (2 * R + 1)), v = acc[th * (2 * R + 1) + rho] / maxv;
        var q = (py * AW + px) * 4;
        img.data[q] = Math.round(10 + 240 * Math.pow(v, 0.65)); img.data[q + 1] = Math.round(18 + 180 * Math.pow(v, 0.8)); img.data[q + 2] = Math.round(30 + 80 * v); img.data[q + 3] = 255;
      }
      ctx.putImageData(img, AX, 14);
      ctx.strokeStyle = '#31445f'; ctx.strokeRect(AX, 14, AW, AH);
      ctx.fillStyle = '#9aabc2'; ctx.fillText('参数空间 (θ, ρ)：每个点画一条正弦曲线，交点变亮', AX, 10);
      // peaks above threshold -> draw best line
      var best = null, T = +thr.value;
      for (var t = 0; t < 180; t++) for (var r = 0; r < 2 * R + 1; r++) {
        var val = acc[t * (2 * R + 1) + r]; if (val < T) continue;
        if (val > (best ? best.v : 0)) best = { t: t, r: r - R, v: val };
      }
      if (best) {
        var ang = best.t * Math.PI / 180, co = Math.cos(ang), si = Math.sin(ang), p1 = null, p2 = null;
        for (var xx = 0; xx < IW; xx++) {
          if (Math.abs(si) < 1e-3) continue;
          var yy = (best.r - xx * co) / si;
          if (yy >= 0 && yy < IH) { if (!p1) p1 = [xx, yy]; p2 = [xx, yy]; }
        }
        if (p1) { ctx.strokeStyle = '#f1c477'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(8 + p1[0], 14 + p1[1]); ctx.lineTo(8 + p2[0], 14 + p2[1]); ctx.stroke(); }
        ctx.fillStyle = '#f1c477'; ctx.font = '12px sans-serif'; ctx.fillText('峰值票数 ' + best.v + '  → 直线 θ=' + best.t + '°, ρ=' + best.r, AX, 272);
      }
      thrO.textContent = T;
    }
    function stop() { playing = false; clearTimeout(timer); btn.textContent = '▶ 开始投票'; }
    function voteNext() {
      if (!playing) return;
      if (revealed >= pts.length) { stop(); st.textContent = '投票结束：累加器峰值对应穿过最多边缘点的直线。提高阈值可减少假直线，但也可能漏掉证据较弱的真实直线。'; draw(); return; }
      var p = pts[revealed], cos = [], sin = [];
      for (var t = 0; t < 180; t++) {
        var a = t * Math.PI / 180, rho = Math.round(p[0] * Math.cos(a) + p[1] * Math.sin(a)) + R;
        if (rho >= 0 && rho <= 2 * R) acc[t * (2 * R + 1) + rho]++;
      }
      revealed++; draw(); st.textContent = '第 ' + revealed + '/' + pts.length + ' 个边缘点投票：它在 (θ,ρ) 空间是一条正弦曲线。';
      timer = setTimeout(voteNext, 120);
    }
    btn.addEventListener('click', function () {
      if (playing) { stop(); return; }
      reset(); revealed = 0; playing = true; btn.textContent = '⏸ 暂停'; draw(); voteNext();
    });
    thr.addEventListener('input', function () { thrO.textContent = thr.value; draw(); });
    reset(); draw(); st.textContent = '点击“开始投票”，观察每个边缘点如何在参数空间画出正弦曲线，并在交点处累加。';
  }

  /* 08 template matching on a small synthetic scene */
  function labMatch(root) {
    var c = qs('#labMatch', root), method = qs('#labMatchMethod', root), off = qs('#labMatchOffset', root), btn = qs('#labMatchPlay', root), st = qs('#labMatchStatus', root);
    var offO = qs('#labMatchOffsetOut', root), W = 160, H = 120, TW = 24, TH = 24, SW = 300, SH = 210;
    var search = new Float32Array(W * H), tpl = new Float32Array(TW * TH), resp = null, timer = null, playing = false, reveal = 0;
    (function build() {
      for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) search[y * W + x] = 95 + 18 * Math.sin(x * 0.09) + 12 * Math.cos(y * 0.11) + ((x * 13 + y * 7) % 11);
      for (var j = 0; j < TH; j++) for (var i = 0; i < TW; i++) tpl[j * TW + i] = 60 + i * 4 + j * 2 + (i > 8 && i < 16 && j > 6 && j < 18 ? 70 : 0);
      for (var jj = 0; jj < TH; jj++) for (var ii = 0; ii < TW; ii++) search[(52 + jj) * W + (104 + ii)] = tpl[jj * TW + ii];
    })();
    function currentSearch() {
      var b = +off.value, out = new Float32Array(W * H); for (var i = 0; i < out.length; i++) out[i] = search[i] + b; return out;
    }
    function compute() { return CV.matchTemplate(currentSearch(), W, H, tpl, TW, TH, method.value); }
    function draw(revealRows) {
      var ctx = c.getContext('2d'); ctx.fillStyle = '#060c16'; ctx.fillRect(0, 0, c.width, c.height);
      var cur = currentSearch(), tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H;
      var tc = tmp.getContext('2d'), im = tc.createImageData(W, H);
      for (var i = 0; i < W * H; i++) { var v = Math.max(0, Math.min(255, Math.round(cur[i]))), p = i * 4; im.data[p] = im.data[p + 1] = im.data[p + 2] = v; im.data[p + 3] = 255; }
      tc.putImageData(im, 0, 0); ctx.drawImage(tmp, 8, 14, SW, SH);
      ctx.strokeStyle = '#31445f'; ctx.strokeRect(8, 14, SW, SH);
      ctx.fillStyle = '#9aabc2'; ctx.font = '12px sans-serif'; ctx.fillText('搜索图（整体亮度偏移 ' + off.value + '）', 8, 10);
      if (!resp) return;
      var R = resp.w, RH = resp.h, best = null, lo = 1e9, hi = -1e9, bestLow = true;
      for (var y = 0; y < RH; y++) for (var x = 0; x < R; x++) { var sc = resp.data[y * R + x]; if (sc < lo) lo = sc; if (sc > hi) hi = sc; }
      var wantMin = method.value === 'sqdiff';
      for (var y2 = 0; y2 < RH; y2++) for (var x2 = 0; x2 < R; x2++) {
        var s = resp.data[y2 * R + x2]; if (!best || (wantMin ? s < best.s : s > best.s)) best = { x: x2, y: y2, s: s };
      }
      // response heatmap
      var AW = 280, AH = 210, img = ctx.createImageData(AW, AH);
      for (var py = 0; py < AH; py++) for (var px = 0; px < AW; px++) {
        var rx = Math.min(R - 1, Math.floor(px / AW * R)), ry = Math.min(RH - 1, Math.floor(py / AH * RH));
        var rowOn = revealRows == null || ry <= revealRows;
        var sv = resp.data[ry * R + rx], norm = wantMin ? 1 - (sv - lo) / Math.max(1e-6, hi - lo) : (sv - lo) / Math.max(1e-6, hi - lo);
        var q = (py * AW + px) * 4; var on = rowOn ? Math.pow(Math.max(0, norm), 1.4) : 0;
        img.data[q] = Math.round(10 + 240 * on); img.data[q + 1] = Math.round(18 + 170 * on); img.data[q + 2] = Math.round(30 + 110 * on); img.data[q + 3] = 255;
      }
      ctx.putImageData(img, 320, 14); ctx.strokeStyle = '#31445f'; ctx.strokeRect(320, 14, AW, AH);
      ctx.fillStyle = '#9aabc2'; ctx.fillText('响应图（' + method.options[method.selectedIndex].text.split('（')[0] + '）', 320, 10);
      if (revealRows == null || revealRows >= RH - 1) {
        var bx = 8 + (best.x + TW / 2) / W * SW, by = 14 + (best.y + TH / 2) / H * SH;
        ctx.strokeStyle = '#f1c477'; ctx.lineWidth = 2.5; ctx.strokeRect(bx - TW / 2 / W * SW, by - TH / 2 / H * SH, TW / W * SW, TH / H * SH);
      }
    }
    function stop() { playing = false; clearTimeout(timer); btn.textContent = '▶ 播放滑窗'; }
    function start() {
      if (!resp) resp = compute();
      stop(); playing = true; btn.textContent = '⏸ 暂停'; reveal = 0;
      function tick() {
        if (!playing) return;
        draw(reveal); st.textContent = '模板在搜索图上逐格移动，响应图第 ' + (reveal + 1) + '/' + resp.h + ' 行已填充。';
        if (reveal >= resp.h - 1) { stop(); draw(null); showResult(); return; }
        reveal += Math.max(1, Math.ceil(resp.h / 40)); timer = setTimeout(tick, 35);
      }
      tick();
    }
    function showResult() {
      var wantMin = method.value === 'sqdiff', best = null;
      for (var y = 0; y < resp.h; y++) for (var x = 0; x < resp.w; x++) { var s = resp.data[y * resp.w + x]; if (!best || (wantMin ? s < best.s : s > best.s)) best = { x: x, y: y, s: s }; }
      st.textContent = '最佳位置 (' + best.x + ',' + best.y + ')，分数 ' + fmt(best.s, 3) + (wantMin ? '（SQDIFF 越低越好）' : '（越高越好）') + '。拖动亮度偏移：CCORR 会受整体亮度影响，CCOEFF 先减去均值更稳。';
    }
    function refresh() {
      stop(); resp = compute(); reveal = resp.h - 1; draw(null); showResult();
    }
    btn.addEventListener('click', function () { if (playing) { stop(); return; } resp = compute(); start(); });
    method.addEventListener('change', refresh);
    off.addEventListener('input', function () { offO.textContent = off.value; refresh(); });
    refresh();
  }

  var labs = { hist: labHist, kernel: labKernel, profile: labProfile, threshold: labThreshold, morph: labMorph, cc: labCC, hough: labHough, match: labMatch };
  function init() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-lab]'), function (root) {
      var fn = labs[root.getAttribute('data-lab')]; if (!fn) return;
      try { fn(root); } catch (e) { var s = root.querySelector('.p2-lab-status'); if (s) s.textContent = '实验初始化失败：' + e.message; }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
