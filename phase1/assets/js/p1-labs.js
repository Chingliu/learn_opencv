/* Phase 1 v2 — concept labs driven by one real sample image. */
(function () {
  'use strict';
  var P1 = window.P1;
  function qs(s, r) { return (r || document).querySelector(s); }
  function qsa(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }

  function drawPixels(canvas, imgData, w, h) { canvas.width = w; canvas.height = h; canvas.getContext('2d').putImageData(imgData, 0, 0); }

  /* 01 sampling + quantization */
  function labSampling(root) {
    var c = qs('#labSampling', root), grid = qs('#sampGrid', root), bits = qs('#sampBits', root), st = qs('#sampStatus', root);
    var src = null, W = 320, H = 240;
    function render() {
      if (!src) return;
      var g = +grid.value, b = +bits.value, lw = Math.max(1, Math.round(W / g)), lh = Math.max(1, Math.round(H / g));
      var low = document.createElement('canvas'); low.width = lw; low.height = lh;
      var lctx = low.getContext('2d', { willReadFrequently: true });
      lctx.imageSmoothingEnabled = g > 1; lctx.drawImage(src, 0, 0, lw, lh);
      var im = lctx.getImageData(0, 0, lw, lh), d = im.data, levels = Math.pow(2, b), step = 255 / (levels - 1);
      for (var i = 0; i < d.length; i += 4) {
        d[i] = Math.round(Math.round(d[i] / step) * step);
        d[i + 1] = Math.round(Math.round(d[i + 1] / step) * step);
        d[i + 2] = Math.round(Math.round(d[i + 2] / step) * step);
      }
      lctx.putImageData(im, 0, 0);
      c.width = 480; c.height = 360; var ctx = c.getContext('2d'); ctx.imageSmoothingEnabled = false;
      ctx.drawImage(low, 0, 0, 480, 360);
      st.textContent = '原图 640×480 = 307,200 像素。当前按 1/' + g + ' 采样 → ' + Math.round(640 / g) + '×' + Math.round(480 / g) + ' 像素（共 ' + (lw * lh) + ' 个采样点）；量化 ' + b + ' bit → 每通道 ' + levels + ' 级。像素越少/位深越低，马赛克与色阶断层越明显。';
    }
    P1.getSample().then(function (im) { src = im; render(); }).catch(function (e) { st.textContent = '样例图加载失败：' + e.message; });
    grid.addEventListener('change', render); bits.addEventListener('change', render);
  }

  /* 02 real pixel inspector */
  function labPixel(root) {
    var c = qs('#labPixel', root), z = qs('#labPixelZoom', root), st = qs('#labPixelStatus', root);
    var src = null, W = 320, H = 240, data = null, last = { x: 160, y: 120 };
    function draw() {
      c.width = 480; c.height = 360; var ctx = c.getContext('2d'); ctx.imageSmoothingEnabled = false;
      ctx.drawImage(src, 0, 0, 480, 360);
      var px = last.x / W * 480, py = last.y / H * 360;
      ctx.strokeStyle = '#ffd166'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(px, 0); ctx.lineTo(px, 360); ctx.moveTo(0, py); ctx.lineTo(480, py); ctx.stroke();
      ctx.strokeStyle = '#fff'; ctx.strokeRect(px - 3, py - 3, 6, 6);
      // zoom 8x8
      z.width = 160; z.height = 160; var zc = z.getContext('2d'); zc.imageSmoothingEnabled = false;
      var cell = 20, x0 = Math.max(0, Math.min(W - 8, last.x - 4)), y0 = Math.max(0, Math.min(H - 8, last.y - 4));
      for (var j = 0; j < 8; j++) for (var i = 0; i < 8; i++) {
        var p = ((y0 + j) * W + (x0 + i)) * 4;
        zc.fillStyle = 'rgb(' + data[p] + ',' + data[p + 1] + ',' + data[p + 2] + ')';
        zc.fillRect(i * cell, j * cell, cell - 1, cell - 1);
        if (x0 + i === last.x && y0 + j === last.y) { zc.strokeStyle = '#fff'; zc.lineWidth = 2; zc.strokeRect(i * cell + 1, j * cell + 1, cell - 3, cell - 3); }
      }
      var q = (last.y * W + last.x) * 4, r = data[q], g = data[q + 1], b = data[q + 2];
      var X = last.x * 2, Y = last.y * 2; // 640x480 coordinates
      st.innerHTML = '样例图坐标：<b>x=' + X + ', y=' + Y + '</b>（640×480）→ rows=480, cols=640；<b>at&lt;Vec3b&gt;(y, x) = at(' + Y + ', ' + X + ')</b><br>' +
        'BGR = (' + b + ', ' + g + ', ' + r + ')　RGB = (' + r + ', ' + g + ', ' + b + ')　灰度(加权) = ' + P1.gray(r, g, b);
      if (window.P1 && P1.rgb3d) P1.rgb3d.setMarker([r, g, b]);
    }
    function pick(e) {
      var rect = c.getBoundingClientRect();
      var x = Math.max(0, Math.min(W - 1, Math.floor((e.clientX - rect.left) / rect.width * W)));
      var y = Math.max(0, Math.min(H - 1, Math.floor((e.clientY - rect.top) / rect.height * H)));
      last = { x: x, y: y }; draw();
    }
    P1.getSample().then(function (im) {
      src = im; var cv = document.createElement('canvas'); cv.width = W; cv.height = H;
      var cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(im, 0, 0, W, H);
      data = cx.getImageData(0, 0, W, H).data; draw();
    }).catch(function (e) { st.textContent = '样例图加载失败：' + e.message; });
    c.addEventListener('pointermove', pick); c.addEventListener('click', pick);
  }

  /* 03 gray weights */
  function labGray(root) {
    var c = qs('#labGray', root), mode = qs('#grayMode', root), wr = qs('#grayR', root), wg = qs('#grayG', root), wb = qs('#grayB', root);
    var wrO = qs('#grayROut', root), wgO = qs('#grayGOut', root), wbO = qs('#grayBOut', root), st = qs('#grayStatus', root);
    var srcData = null, W = 320, H = 240;
    function sync() {
      var m = mode.value;
      if (m === 'avg') { wr.value = 0.333; wg.value = 0.333; wb.value = 0.333; }
      else if (m === 'weighted') { wr.value = 0.299; wg.value = 0.587; wb.value = 0.114; }
      wr.disabled = wg.disabled = wb.disabled = (m !== 'custom');
      render();
    }
    function render() {
      if (!srcData) return;
      var R = +wr.value, G = +wg.value, B = +wb.value;
      wrO.textContent = R.toFixed(3); wgO.textContent = G.toFixed(3); wbO.textContent = B.toFixed(3);
      var im = new ImageData(new Uint8ClampedArray(srcData), W, H);
      for (var i = 0; i < im.data.length; i += 4) {
        var g = P1.clamp(Math.round(R * im.data[i] + G * im.data[i + 1] + B * im.data[i + 2]), 0, 255);
        im.data[i] = im.data[i + 1] = im.data[i + 2] = g;
      }
      drawPixels(c, im, W, H);
      st.innerHTML = '权重：R=' + R.toFixed(3) + ' G=' + G.toFixed(3) + ' B=' + B.toFixed(3) + '（和为 ' + (R + G + B).toFixed(3) + '）。纯色换算：红→' + Math.round(R * 255) + '，绿→' + Math.round(G * 255) + '，蓝→' + Math.round(B * 255) + '。OpenCV 的 <code>COLOR_BGR2GRAY</code> 固定使用 0.299R+0.587G+0.114B。';
    }
    P1.getSample().then(function (im) {
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(im, 0, 0, W, H); srcData = cx.getImageData(0, 0, W, H).data; sync();
    }).catch(function (e) { st.textContent = '样例图加载失败：' + e.message; });
    mode.addEventListener('change', sync);
    [wr, wg, wb].forEach(function (el) { el.addEventListener('input', function () { mode.value = 'custom'; wr.disabled = wg.disabled = wb.disabled = false; render(); }); });
  }

  /* 04 channels + HSV */
  function labChannels(root) {
    var c = qs('#labChannels', root), mode = qs('#chMode', root), st = qs('#chStatus', root), srcData = null, W = 320, H = 240;
    function render() {
      if (!srcData) return;
      var im = new ImageData(new Uint8ClampedArray(srcData), W, H), m = mode.value, d = im.data;
      for (var i = 0; i < d.length; i += 4) {
        var r = d[i], g = d[i + 1], b = d[i + 2];
        if (m === 'swap') { d[i] = b; d[i + 2] = r; }
        else if (m === 'onlyR') { d[i + 1] = d[i + 2] = 0; }
        else if (m === 'onlyG') { d[i] = d[i + 2] = 0; }
        else if (m === 'onlyB') { d[i] = d[i + 1] = 0; }
      }
      drawPixels(c, im, W, H);
      var msg = { orig: '原图（按 RGB 正确显示）', swap: '把 R 与 B 交换：红番茄变蓝、蓝色箱子变红——这就是把 BGR 数据当 RGB 用的典型后果。', onlyR: '只看 R 通道：红色区域最亮，绿色/蓝色区域很暗。', onlyG: '只看 G 通道：绿色蔬菜与箱子最亮。', onlyB: '只看 B 通道：蓝色箱子/冷色区域最亮。' };
      st.textContent = msg[m];
    }
    P1.getSample().then(function (im) {
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(im, 0, 0, W, H); srcData = cx.getImageData(0, 0, W, H).data; render();
    }).catch(function (e) { st.textContent = '样例图加载失败：' + e.message; });
    mode.addEventListener('change', render);
  }
  function labHsv(root) {
    var c = qs('#labHsv', root), hc = qs('#hsvCenter', root), ht = qs('#hsvTol', root), hcO = qs('#hsvCenterOut', root), htO = qs('#hsvTolOut', root), st = qs('#hsvStatus', root);
    var srcData = null, hsv = null, W = 320, H = 240;
    function render() {
      if (!srcData) return;
      var c0 = +hc.value, tol = +ht.value; hcO.textContent = c0; htO.textContent = tol;
      var im = new ImageData(new Uint8ClampedArray(srcData), W, H), d = im.data, hit = 0;
      for (var i = 0, p = 0; i < d.length; i += 4, p++) {
        var dh = Math.abs(hsv[p] - c0); if (dh > 90) dh = 180 - dh;
        if (dh <= tol) { hit++; } else { var g = P1.gray(d[i], d[i + 1], d[i + 2]); d[i] = d[i + 1] = d[i + 2] = Math.round(g * 0.35); }
      }
      drawPixels(c, im, W, H);
      st.textContent = 'OpenCV 8-bit HSV：H 0–179，S/V 0–255。当前保留 H ∈ [' + Math.max(0, c0 - tol) + ', ' + Math.min(179, c0 + tol) + ']（环形）的像素，命中 ' + (hit / (W * H) * 100).toFixed(1) + '%。拖动中心看红色番茄/绿色蔬菜/橙色南瓜分别落在哪些 H 区间。';
    }
    P1.getSample().then(function (im) {
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(im, 0, 0, W, H); srcData = cx.getImageData(0, 0, W, H).data; hsv = new Uint8Array(W * H);
      for (var i = 0, p = 0; i < srcData.length; i += 4, p++) hsv[p] = P1.rgbToHsv(srcData[i], srcData[i + 1], srcData[i + 2])[0];
      render();
    }).catch(function (e) { st.textContent = '样例图加载失败：' + e.message; });
    hc.addEventListener('input', render); ht.addEventListener('input', render);
  }

  /* 05 depth quantize + type calculator + normalization */
  function labDepth(root) {
    var c = qs('#labDepth', root), bits = qs('#depthBits', root), st = qs('#depthStatus', root), srcData = null, W = 320, H = 240;
    function render() {
      if (!srcData) return;
      var b = +bits.value, levels = Math.pow(2, b), step = 255 / (levels - 1);
      var im = new ImageData(new Uint8ClampedArray(srcData), W, H), d = im.data;
      for (var i = 0; i < d.length; i += 4) {
        d[i] = Math.round(Math.round(d[i] / step) * step);
        d[i + 1] = Math.round(Math.round(d[i + 1] / step) * step);
        d[i + 2] = Math.round(Math.round(d[i + 2] / step) * step);
      }
      drawPixels(c, im, W, H);
      st.textContent = b + ' bit/通道 → 每通道 ' + levels + ' 级（' + levels + '³ = ' + (levels * levels * levels).toLocaleString() + ' 种颜色）。1 bit 只剩黑白，4 bit 已能看到明显色带——这就是“位深不足”的量化痕迹。';
    }
    P1.getSample().then(function (im) {
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(im, 0, 0, W, H); srcData = cx.getImageData(0, 0, W, H).data; render();
    }).catch(function (e) { st.textContent = '样例图加载失败：' + e.message; });
    bits.addEventListener('change', render);

    var dt = qs('#matDepth', root), ch = qs('#matCh', root), out = qs('#matCalcOut', root);
    var D = { CV_8U: { code: 0, size: 1, min: 0, max: 255 }, CV_8S: { code: 1, size: 1, min: -128, max: 127 }, CV_16U: { code: 2, size: 2, min: 0, max: 65535 }, CV_16S: { code: 3, size: 2, min: -32768, max: 32767 }, CV_32F: { code: 5, size: 4, min: -1e38, max: 1e38 }, CV_64F: { code: 6, size: 8, min: -1e308, max: 1e308 } };
    function calc() {
      var d = D[dt.value], n = +ch.value, type = d.code + ((n - 1) << 3), elem = d.size * n, step = 640 * elem, total = 640 * 480;
      out.innerHTML = '<b>cv::Mat(480, 640, ' + dt.value.replace('CV_', 'CV_') + (n > 1 ? 'C' + n : 'C1') + ')</b><br>' +
        'channels=' + n + '　depth=' + d.code + '　type=' + type + '<br>elemSize=' + elem + ' B　elemSize1=' + d.size + ' B　step=' + step + ' B/行<br>' +
        'total=' + total.toLocaleString() + ' 像素　数据=' + (total * elem).toLocaleString() + ' B（' + (total * elem / 1024 / 1024).toFixed(2) + ' MB）<br>取值范围：[' + d.min + ', ' + d.max + ']';
    }
    dt.addEventListener('change', calc); ch.addEventListener('change', calc); calc();

    var nv = qs('#normVal', root), nvo = qs('#normOut', root), nvO = qs('#normOutVal', root);
    function norm() {
      var v = +nv.value; if (nvO) nvO.textContent = v;
      nvo.innerHTML = 'pixel = ' + v + '　→　<b>convertTo(dst, CV_32F, 1.0/255.0)</b> = ' + (v / 255).toFixed(6) + '<br>' +
        '<span style="color:#a65b12">错误：convertTo(dst, CV_32F) 只改类型 → ' + v + '.000000（仍是 0–255 刻度）</span><br>' +
        '<span style="color:#a65b12">错误：整数除法 pixel / 255 = ' + Math.floor(v / 255) + '（255 时会变成 1，其余全是 0）</span>';
    }
    nv.addEventListener('input', norm); norm();
  }

  /* 06 matrix inspector */
  function labMatrix(root) {
    var c = qs('#labMatrixImg', root), table = qs('#labMatrixTable', root), st = qs('#labMatrixStatus', root);
    var srcData = null, W = 320, H = 240, X0 = 152, Y0 = 112, sel = { r: 0, c: 0 };
    function draw() {
      if (!srcData) return;
      c.width = 320; c.height = 240; var ctx = c.getContext('2d'); ctx.imageSmoothingEnabled = false;
      var im = new ImageData(new Uint8ClampedArray(srcData), W, H); var tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H; tmp.getContext('2d').putImageData(im, 0, 0);
      ctx.drawImage(tmp, 0, 0);
      ctx.strokeStyle = '#ffd166'; ctx.lineWidth = 2; ctx.strokeRect(X0 - 1, Y0 - 1, 8, 8);
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.strokeRect(X0 + sel.c, Y0 + sel.r, 1, 1);
      ctx.fillStyle = '#ffd166'; ctx.font = '12px sans-serif'; ctx.fillText('8×8 区域（放大查看）', 8, 16);
      var val = srcData[((Y0 + sel.r) * W + (X0 + sel.c)) * 4];
      st.innerHTML = '矩阵 A 的行 = 图像 y，列 = 图像 x。当前高亮：<b>A(' + sel.r + ', ' + sel.c + ') = ' + val + '</b>；对应原图坐标 x=' + ((X0 + sel.c) * 2) + ', y=' + ((Y0 + sel.r) * 2) + '，即 <code>img.at&lt;uchar&gt;(' + ((Y0 + sel.r) * 2) + ', ' + ((X0 + sel.c) * 2) + ')</code>。';
    }
    P1.getSample().then(function (im) {
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(im, 0, 0, W, H); srcData = cx.getImageData(0, 0, W, H).data;
      table.innerHTML = '';
      for (var r = 0; r < 8; r++) for (var cc = 0; cc < 8; cc++) {
        var p = ((Y0 + r) * W + (X0 + cc)) * 4;
        var v = Math.round(0.299 * srcData[p] + 0.587 * srcData[p + 1] + 0.114 * srcData[p + 2]);
        var b = document.createElement('button'); b.type = 'button'; b.textContent = v; b.dataset.r = r; b.dataset.c = cc;
        b.addEventListener('mouseenter', function () { sel = { r: +this.dataset.r, c: +this.dataset.c }; draw(); });
        b.addEventListener('focus', function () { sel = { r: +this.dataset.r, c: +this.dataset.c }; draw(); });
        b.addEventListener('click', function () { sel = { r: +this.dataset.r, c: +this.dataset.c }; draw(); });
        table.appendChild(b);
      }
      draw();
    }).catch(function (e) { st.textContent = '样例图加载失败：' + e.message; });
  }

  /* 07 Mat header simulator */
  function labMat(root) {
    var rows = qs('#matRows', root), cols = qs('#matCols', root), type = qs('#matType', root), roi = qs('#matRoi', root), out = qs('#matFields', root);
    var TYPES = {
      CV_8UC1: { ch: 1, d: 0, sz: 1 }, CV_8UC3: { ch: 3, d: 0, sz: 1 }, CV_8UC4: { ch: 4, d: 0, sz: 1 },
      CV_16UC1: { ch: 1, d: 2, sz: 2 }, CV_16UC3: { ch: 3, d: 2, sz: 2 }, CV_32FC1: { ch: 1, d: 5, sz: 4 }, CV_32FC3: { ch: 3, d: 5, sz: 4 }
    };
    function render() {
      var r = Math.max(1, Math.min(4096, +rows.value || 480)), c = Math.max(1, Math.min(4096, +cols.value || 640));
      var t = TYPES[type.value], elem = t.sz * t.ch, fullStep = c * elem, isRoi = roi.checked;
      var w = isRoi ? Math.max(1, Math.floor(c / 3)) : c, step = isRoi ? fullStep : c * elem, continuous = !isRoi;
      var typeCode = t.d + ((t.ch - 1) << 3), total = r * w;
      out.innerHTML =
        '<div><span>rows（高）</span><b>' + r + '</b></div><div><span>cols（宽）</span><b>' + w + '</b></div>' +
        '<div><span>channels</span><b>' + t.ch + '</b></div><div><span>depth</span><b>' + t.d + '</b></div>' +
        '<div><span>type()</span><b>' + typeCode + '</b></div><div><span>elemSize()</span><b>' + elem + ' B</b></div>' +
        '<div><span>elemSize1()</span><b>' + t.sz + ' B</b></div><div><span>step</span><b>' + step + ' B/行</b></div>' +
        '<div><span>total()</span><b>' + total.toLocaleString() + '</b></div><div><span>data 字节</span><b>' + (total * elem).toLocaleString() + ' B</b></div>' +
        '<div><span>isContinuous()</span><b>' + (continuous ? 'true' : 'false') + '</b></div><div><span>sizeof(Mat)</span><b>约几十 B（头）</b></div>';
    }
    [rows, cols, type, roi].forEach(function (el) { el.addEventListener('input', render); el.addEventListener('change', render); });
    render();
  }

  /* 08 memory / copy / ROI */
  function labMemory(root) {
    var ca = qs('#memA', root), cb = qs('#memB', root), mode = qs('#memMode', root), btn = qs('#memToggle', root), st = qs('#memStatus', root);
    var src = null, W = 320, H = 240, base = null, modified = false;
    var RX = 80, RY = 60, RW = 160, RH = 120;
    function setRed(data, x0, y0, w, h) {
      for (var y = y0; y < y0 + h; y++) for (var x = x0; x < x0 + w; x++) {
        if (x < 0 || y < 0 || x >= W || y >= H) continue;
        var p = (y * W + x) * 4; data[p] = 235; data[p + 1] = 40; data[p + 2] = 40; data[p + 3] = 255;
      }
    }
    function drawScaled(canvas, data, w, h) {
      canvas.width = 240; canvas.height = 180; var ctx = canvas.getContext('2d'); ctx.imageSmoothingEnabled = false;
      var tmp = document.createElement('canvas'); tmp.width = w; tmp.height = h; tmp.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(data), w, h), 0, 0);
      ctx.drawImage(tmp, 0, 0, 240, 180);
      if (w === W) { ctx.strokeStyle = '#ffd166'; ctx.lineWidth = 2; ctx.strokeRect(RX / W * 240, RY / H * 180, RW / W * 240, RH / H * 180); }
    }
    function render() {
      if (!base) return;
      var m = mode.value, A = new Uint8ClampedArray(base), B, msg = '';
      if (m === 'share') {
        B = A; // same underlying array
        if (modified) setRed(B, RX + RW / 2 - 10, RY + RH / 2 - 10, 20, 20);
        drawScaled(ca, A, W, H); drawScaled(cb, B, W, H);
        msg = '<b>b = a（浅拷贝）</b>：b.data == a.data（同一块像素，引用计数 +1），step=960，isContinuous=true。修改 B 的像素 → A 也变红。';
      } else if (m === 'clone') {
        B = new Uint8ClampedArray(base);
        if (modified) setRed(B, RX + RW / 2 - 10, RY + RH / 2 - 10, 20, 20);
        drawScaled(ca, A, W, H); drawScaled(cb, B, W, H);
        msg = '<b>b = a.clone()（深拷贝）</b>：b.data 指向新内存，step=960，isContinuous=true。修改 B → A 不变。';
      } else if (m === 'roi') {
        B = new Uint8ClampedArray(RW * RH * 4);
        for (var y = 0; y < RH; y++) for (var x = 0; x < RW; x++) {
          var sp = ((RY + y) * W + (RX + x)) * 4, dp = (y * RW + x) * 4;
          B[dp] = base[sp]; B[dp + 1] = base[sp + 1]; B[dp + 2] = base[sp + 2]; B[dp + 3] = 255;
        }
        if (modified) setRed(A, RX + RW / 2 - 10, RY + RH / 2 - 10, 20, 20);
        drawScaled(ca, A, W, H); drawScaled(cb, A.slice(0) && (function () { // build B view from possibly modified A
          var out = new Uint8ClampedArray(RW * RH * 4);
          for (var yy = 0; yy < RH; yy++) for (var xx = 0; xx < RW; xx++) { var s = ((RY + yy) * W + (RX + xx)) * 4, d = (yy * RW + xx) * 4; out[d] = A[s]; out[d + 1] = A[s + 1]; out[d + 2] = A[s + 2]; out[d + 3] = 255; }
          return out;
        })(), RW, RH);
        msg = '<b>roi = a(rect)（ROI 视图）</b>：roi 与原图共享像素，但 roi.step 仍等于原图 960 B/行（≠ 160×3），isContinuous=false。修改 ROI → 原图对应位置变红。';
      } else {
        var C = new Uint8ClampedArray(RW * RH * 4);
        for (var y2 = 0; y2 < RH; y2++) for (var x2 = 0; x2 < RW; x2++) {
          var sp2 = ((RY + y2) * W + (RX + x2)) * 4, dp2 = (y2 * RW + x2) * 4;
          C[dp2] = base[sp2]; C[dp2 + 1] = base[sp2 + 1]; C[dp2 + 2] = base[sp2 + 2]; C[dp2 + 3] = 255;
        }
        if (modified) setRed(C, RW / 2 - 10, RH / 2 - 10, 20, 20);
        drawScaled(ca, A, W, H); drawScaled(cb, C, RW, RH);
        msg = '<b>roi = a(rect).clone()</b>：ROI 被深拷贝成连续内存（step=480，isContinuous=true）。修改 ROI 副本 → 原图不变。';
      }
      st.innerHTML = msg;
    }
    P1.getSample().then(function (im) {
      src = im; var cv = document.createElement('canvas'); cv.width = W; cv.height = H; var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(im, 0, 0, W, H); base = cx.getImageData(0, 0, W, H).data; render();
    }).catch(function (e) { st.textContent = '样例图加载失败：' + e.message; });
    mode.addEventListener('change', function () { modified = false; btn.textContent = '把 B/ROI 中心像素改成红色'; render(); });
    btn.addEventListener('click', function () { modified = !modified; btn.textContent = modified ? '还原' : '把 B/ROI 中心像素改成红色'; render(); });
  }

  /* 09 IO pipeline */
  function labIO(root) {
    var c = qs('#ioCanvas', root), info = qs('#ioInfo', root), st = qs('#ioStatus', root), prev = qs('#ioPrev', root), next = qs('#ioNext', root), play = qs('#ioPlay', root);
    var src = null, idx = 0, timer = null, playing = false;
    var stages = [
      { name: 'input.jpg（磁盘文件）', rows: '—', cols: '—', ch: '—', type: 'JPEG 压缩字节', mem: '—', file: '约 125 KB（编码后）', desc: '文件里是压缩后的字节流，不是像素矩阵；大小取决于内容和压缩质量。' },
      { name: 'imread → cv::Mat（BGR）', rows: 480, cols: 640, ch: 3, type: 'CV_8UC3（type=16）', mem: '921,600 B（0.88 MB）', file: '—', desc: '解码成 480×640×3 的 uint8 像素矩阵；默认按 BGR 顺序。' },
      { name: 'cvtColor → 灰度 Mat', rows: 480, cols: 640, ch: 1, type: 'CV_8UC1（type=0）', mem: '307,200 B（0.29 MB）', file: '—', desc: '三通道合成一个亮度通道，内存变为 1/3。' },
      { name: 'resize → 320×240', rows: 240, cols: 320, ch: 1, type: 'CV_8UC1', mem: '76,800 B（0.07 MB）', file: '—', desc: '像素网格减半，rows/cols 改变；这是真正的重采样，不是只改显示大小。' },
      { name: 'imwrite → output.png', rows: 240, cols: 320, ch: 1, type: 'PNG 文件', mem: '—', file: '约 70–120 KB（取决于内容）', desc: '把 Mat 编码写回磁盘；文件大小与内存字节数不是一回事。' }
    ];
    function draw() {
      if (!src) return;
      c.width = 320; c.height = 240; var ctx = c.getContext('2d'); ctx.imageSmoothingEnabled = false;
      if (idx <= 1) ctx.drawImage(src, 0, 0, 320, 240);
      else if (idx === 2) { ctx.filter = 'grayscale(1)'; ctx.drawImage(src, 0, 0, 320, 240); ctx.filter = 'none'; }
      else { ctx.filter = 'grayscale(1)'; ctx.drawImage(src, 0, 0, 320, 240); ctx.filter = 'none'; ctx.fillStyle = '#ffd16622'; ctx.fillRect(0, 0, 320, 240); }
      var s = stages[idx];
      info.innerHTML = '<table class="p1-table" style="margin:0"><tr><th>阶段</th><td>' + s.name + '</td></tr><tr><th>rows / cols</th><td>' + s.rows + ' / ' + s.cols + '</td></tr><tr><th>channels</th><td>' + s.ch + '</td></tr><tr><th>type</th><td>' + s.type + '</td></tr><tr><th>内存</th><td>' + s.mem + '</td></tr><tr><th>文件</th><td>' + s.file + '</td></tr></table>';
      st.textContent = '第 ' + (idx + 1) + '/5 步：' + s.desc;
      prev.disabled = idx === 0; next.disabled = idx === 4;
    }
    function stop() { playing = false; clearTimeout(timer); play.textContent = '▶ 播放流水线'; }
    function tick() { if (!playing) return; if (idx >= 4) { stop(); return; } idx++; draw(); timer = setTimeout(tick, 1500); }
    P1.getSample().then(function (im) { src = im; draw(); }).catch(function (e) { st.textContent = '样例图加载失败：' + e.message; });
    prev.addEventListener('click', function () { stop(); idx = Math.max(0, idx - 1); draw(); });
    next.addEventListener('click', function () { stop(); idx = Math.min(4, idx + 1); draw(); });
    play.addEventListener('click', function () { if (playing) { stop(); return; } if (idx >= 4) idx = 0; playing = true; play.textContent = '⏸ 暂停'; draw(); timer = setTimeout(tick, 900); });
  }

  /* 10 id card check + optional local preview */
  function labIdCard(root) {
    var btn = qs('#idCheck', root), reveal = qs('#idReveal', root), fb = qs('#idFeedback', root), inputs = qsa('.id-field', root);
    var upload = qs('#idUpload', root), upOut = qs('#idUploadOut', root);
    function check() {
      var ok = 0;
      inputs.forEach(function (inp) {
        var v = inp.value.trim().replace(/,/g, '').toLowerCase();
        var ans = inp.getAttribute('data-answer').toLowerCase();
        var good = v === ans || (ans === 'true' && v === '1') || (ans === 'false' && v === '0');
        inp.classList.toggle('ok', good); inp.classList.toggle('bad', !good); if (good) ok++;
      });
      fb.textContent = (ok === inputs.length ? '全部答对：' : '答对 ' + ok + ' / ' + inputs.length + ' 项。红色框表示与样例图 640×480 CV_8UC3 的预期不一致；') + (ok === inputs.length ? '' : '可点“填入答案”对照。');
    }
    btn.addEventListener('click', check);
    reveal.addEventListener('click', function () { inputs.forEach(function (inp) { inp.value = inp.getAttribute('data-answer'); inp.classList.remove('bad'); inp.classList.add('ok'); }); fb.textContent = '已填入样例图的预期输出；请对照 C++ 示例实际运行结果。'; });
    if (upload) upload.addEventListener('change', function () {
      var f = upload.files && upload.files[0]; if (!f) return;
      var im = new Image(); im.onload = function () { upOut.textContent = '浏览器读取到：' + im.naturalWidth + ' × ' + im.naturalHeight + '，宽高比 ' + (im.naturalWidth / im.naturalHeight).toFixed(2) + '。这只是浏览器端检查，不是 OpenCV；通道/类型/step 仍需 C++ 读取。'; URL.revokeObjectURL(im.src); };
      im.onerror = function () { upOut.textContent = '无法作为图片读取该文件。'; };
      im.src = URL.createObjectURL(f);
    });
  }

  var labs = { sampling: labSampling, pixel: labPixel, gray: labGray, channels: labChannels, hsv: labHsv, depth: labDepth, matrix: labMatrix, mat: labMat, memory: labMemory, io: labIO, idcard: labIdCard };
  function init() {
    qsa('[data-lab]').forEach(function (root) {
      var fn = labs[root.getAttribute('data-lab')]; if (!fn) return;
      try { fn(root); } catch (e) { var s = qs('.lab-status', root); if (s) s.textContent = '实验初始化失败：' + e.message; }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
