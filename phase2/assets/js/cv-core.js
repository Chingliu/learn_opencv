/* Phase 2 v2 — small, dependency-free teaching implementations (not OpenCV-exact). */
(function () {
  'use strict';
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

  function toGrayFromImageData(data, w, h) {
    var g = new Float32Array(w * h);
    for (var i = 0, p = 0; i < g.length; i++, p += 4) {
      g[i] = 0.299 * data[p] + 0.587 * data[p + 1] + 0.114 * data[p + 2];
    }
    return g;
  }

  function gaussianBlur(gray, w, h, sigma) {
    sigma = sigma || 1;
    var r = Math.max(1, Math.ceil(sigma * 3));
    var k = new Float32Array(2 * r + 1), sum = 0, i;
    for (i = -r; i <= r; i++) { k[i + r] = Math.exp(-(i * i) / (2 * sigma * sigma)); sum += k[i + r]; }
    for (i = 0; i < k.length; i++) k[i] /= sum;
    var tmp = new Float32Array(w * h), out = new Float32Array(w * h), x, y, s, j;
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      s = 0;
      for (j = -r; j <= r; j++) s += gray[y * w + clamp(x + j, 0, w - 1)] * k[j + r];
      tmp[y * w + x] = s;
    }
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      s = 0;
      for (j = -r; j <= r; j++) s += tmp[clamp(y + j, 0, h - 1) * w + x] * k[j + r];
      out[y * w + x] = s;
    }
    return out;
  }

  function medianFilter(gray, w, h, k) {
    var r = (k - 1) >> 1, out = new Float32Array(w * h), buf = new Float32Array(k * k), x, y, i, j, n;
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      n = 0;
      for (j = -r; j <= r; j++) for (i = -r; i <= r; i++) buf[n++] = gray[clamp(y + j, 0, h - 1) * w + clamp(x + i, 0, w - 1)];
      var a = Array.prototype.slice.call(buf, 0, n).sort(function (p, q) { return p - q; });
      out[y * w + x] = a[n >> 1];
    }
    return out;
  }

  function threshold(gray, t, invert) {
    var out = new Uint8Array(gray.length);
    for (var i = 0; i < gray.length; i++) out[i] = (invert ? gray[i] < t : gray[i] > t) ? 255 : 0;
    return out;
  }

  function otsu(gray) {
    var hist = new Float64Array(256), i, t;
    for (i = 0; i < gray.length; i++) hist[clamp(Math.round(gray[i]), 0, 255)]++;
    var total = gray.length, sum = 0;
    for (i = 0; i < 256; i++) sum += i * hist[i];
    var sumB = 0, wB = 0, best = 0, bestVar = -1;
    for (t = 0; t < 256; t++) {
      wB += hist[t];
      if (!wB) continue;
      var wF = total - wB;
      if (!wF) break;
      sumB += t * hist[t];
      var mB = sumB / wB, mF = (sum - sumB) / wF;
      var v = wB * wF * (mB - mF) * (mB - mF);
      if (v > bestVar) { bestVar = v; best = t; }
    }
    return best;
  }

  function integral(gray, w, h) {
    var I = new Float64Array((w + 1) * (h + 1)), x, y;
    for (y = 1; y <= h; y++) {
      var row = 0;
      for (x = 1; x <= w; x++) {
        row += gray[(y - 1) * w + (x - 1)];
        I[y * (w + 1) + x] = I[(y - 1) * (w + 1) + x] + row;
      }
    }
    return I;
  }

  function adaptiveThreshold(gray, w, h, block, C, invert) {
    var I = integral(gray, w, h), r = Math.max(1, block >> 1), out = new Uint8Array(w * h), x, y;
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      var x0 = Math.max(0, x - r), y0 = Math.max(0, y - r), x1 = Math.min(w - 1, x + r), y1 = Math.min(h - 1, y + r);
      var cnt = (x1 - x0 + 1) * (y1 - y0 + 1);
      var sum = I[(y1 + 1) * (w + 1) + (x1 + 1)] - I[y0 * (w + 1) + (x1 + 1)] - I[(y1 + 1) * (w + 1) + x0] + I[y0 * (w + 1) + x0];
      var mean = sum / cnt;
      out[y * w + x] = (invert ? gray[y * w + x] < mean - C : gray[y * w + x] > mean + C) ? 255 : 0;
    }
    return out;
  }

  function kernelOffsets(k, shape) {
    var r = (k - 1) >> 1, offs = [], i, j;
    for (j = -r; j <= r; j++) for (i = -r; i <= r; i++) {
      if (shape === 'ellipse') {
        if ((i * i) / (r * r + 0.5) + (j * j) / (r * r + 0.5) > 1.05) continue;
      } else if (shape === 'cross') {
        if (i !== 0 && j !== 0) continue;
      }
      offs.push([i, j]);
    }
    return offs;
  }

  function morphOnce(mask, w, h, k, shape, isDilate) {
    var offs = kernelOffsets(k, shape), out = new Uint8Array(w * h), x, y, n, i, j, v;
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      v = isDilate ? 0 : 255;
      for (n = 0; n < offs.length; n++) {
        i = x + offs[n][0]; j = y + offs[n][1];
        var on = (i >= 0 && i < w && j >= 0 && j < h) ? mask[j * w + i] : 0;
        if (isDilate) { if (on) { v = 255; break; } }
        else if (!on) { v = 0; break; }
      }
      out[y * w + x] = v;
    }
    return out;
  }

  function morphology(mask, w, h, op, k, shape) {
    if (op === 'erode') return morphOnce(mask, w, h, k, shape, false);
    if (op === 'dilate') return morphOnce(mask, w, h, k, shape, true);
    if (op === 'open') return morphOnce(morphOnce(mask, w, h, k, shape, false), w, h, k, shape, true);
    if (op === 'close') return morphOnce(morphOnce(mask, w, h, k, shape, true), w, h, k, shape, false);
    return mask.slice();
  }

  function connectedComponents(mask, w, h, conn) {
    var labels = new Int32Array(w * h), stats = [{ x: 0, y: 0, w: 0, h: 0, area: 0 }], cents = [[0, 0]];
    var stack = new Int32Array(w * h), count = 0, x, y;
    var nb = conn === 4 ? [[1, 0], [-1, 0], [0, 1], [0, -1]] : [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      var p = y * w + x;
      if (!mask[p] || labels[p]) continue;
      count++;
      var top = 0; stack[top++] = p; labels[p] = count;
      var minx = x, maxx = x, miny = y, maxy = y, area = 0, sx = 0, sy = 0;
      while (top) {
        var q = stack[--top], qx = q % w, qy = (q / w) | 0;
        area++; sx += qx; sy += qy;
        if (qx < minx) minx = qx; if (qx > maxx) maxx = qx;
        if (qy < miny) miny = qy; if (qy > maxy) maxy = qy;
        for (var n = 0; n < nb.length; n++) {
          var nx = qx + nb[n][0], ny = qy + nb[n][1];
          if (nx < 0 || nx >= w || ny < 0 || ny >= h) continue;
          var np = ny * w + nx;
          if (mask[np] && !labels[np]) { labels[np] = count; stack[top++] = np; }
        }
      }
      stats.push({ x: minx, y: miny, w: maxx - minx + 1, h: maxy - miny + 1, area: area });
      cents.push([sx / area, sy / area]);
    }
    return { labels: labels, count: count, stats: stats, centroids: cents };
  }

  function matchTemplate(search, w, h, tpl, tw, th, method) {
    var rw = w - tw + 1, rh = h - th + 1, out = new Float32Array(Math.max(0, rw * rh));
    if (rw <= 0 || rh <= 0) return { w: 0, h: 0, data: out };
    var n = tw * th, sumT = 0, sumT2 = 0, i;
    for (i = 0; i < n; i++) { sumT += tpl[i]; sumT2 += tpl[i] * tpl[i]; }
    var meanT = sumT / n, varT = Math.max(1e-6, sumT2 - sumT * sumT / n);
    for (var y = 0; y < rh; y++) for (var x = 0; x < rw; x++) {
      var sumI = 0, sumI2 = 0, sumIT = 0;
      for (var j = 0; j < th; j++) {
        var row = (y + j) * w + x;
        for (i = 0; i < tw; i++) {
          var v = search[row + i], t = tpl[j * tw + i];
          sumI += v; sumI2 += v * v; sumIT += v * t;
        }
      }
      var score;
      if (method === 'sqdiff') {
        var diff = sumI2 + sumT2 - 2 * sumIT;
        score = diff / Math.max(1e-6, Math.sqrt(sumI2 * sumT2));
      } else if (method === 'ccorr') {
        score = sumIT / Math.max(1e-6, Math.sqrt(sumI2 * sumT2));
      } else {
        var num = sumIT - sumI * sumT / n;
        var den = Math.sqrt(Math.max(1e-6, sumI2 - sumI * sumI / n) * varT);
        score = num / den;
      }
      out[y * rw + x] = score;
    }
    return { w: rw, h: rh, data: out };
  }

  function drawGray(canvas, gray, w, h) {
    canvas.width = w; canvas.height = h;
    var ctx = canvas.getContext('2d'), im = ctx.createImageData(w, h);
    for (var i = 0; i < w * h; i++) {
      var v = clamp(Math.round(gray[i]), 0, 255), p = i * 4;
      im.data[p] = im.data[p + 1] = im.data[p + 2] = v; im.data[p + 3] = 255;
    }
    ctx.putImageData(im, 0, 0);
  }

  function drawMask(canvas, mask, w, h, color) {
    canvas.width = w; canvas.height = h;
    var ctx = canvas.getContext('2d'), im = ctx.createImageData(w, h), c = color || [103, 213, 208];
    for (var i = 0; i < w * h; i++) {
      var p = i * 4, on = mask[i] > 0;
      im.data[p] = on ? c[0] : 6; im.data[p + 1] = on ? c[1] : 12; im.data[p + 2] = on ? c[2] : 22; im.data[p + 3] = 255;
    }
    ctx.putImageData(im, 0, 0);
  }

  function imageToGray(img, w, h) {
    var c = document.createElement('canvas'); c.width = w; c.height = h;
    var ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(img, 0, 0, w, h);
    return toGrayFromImageData(ctx.getImageData(0, 0, w, h).data, w, h);
  }

  window.P2CV = {
    clamp: clamp, toGrayFromImageData: toGrayFromImageData, gaussianBlur: gaussianBlur, medianFilter: medianFilter,
    threshold: threshold, otsu: otsu, adaptiveThreshold: adaptiveThreshold, morphology: morphology,
    connectedComponents: connectedComponents, matchTemplate: matchTemplate, drawGray: drawGray, drawMask: drawMask,
    imageToGray: imageToGray
  };
})();
