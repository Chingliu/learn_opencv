"""Generate phase 2 task frames and reference outputs with OpenCV.

Dev-only tool. The generated images under phase2/assets/img/tasks/ are committed,
so the static site never needs Python or OpenCV at runtime.
"""
import os
import json
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "img", "src")
OUT = os.path.join(ROOT, "assets", "img", "tasks")


def outdir(name):
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    return d


def save_jpg(img, folder, name, maxw=800, quality=84):
    h, w = img.shape[:2]
    if w > maxw:
        img = cv2.resize(img, (maxw, int(round(h * maxw / w))), interpolation=cv2.INTER_AREA)
    path = os.path.join(OUT, folder, name)
    cv2.imwrite(path, img, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return path


def save_png(img, folder, name, maxw=800):
    h, w = img.shape[:2]
    if w > maxw:
        img = cv2.resize(img, (maxw, int(round(h * maxw / w))), interpolation=cv2.INTER_AREA)
    path = os.path.join(OUT, folder, name)
    cv2.imwrite(path, img)
    return path


def read_bgr(name):
    img = cv2.imdecode(np.fromfile(os.path.join(SRC, name), dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError("missing source " + name)
    return img


def crop_resize(img, box, size):
    x0, y0, x1, y1 = box
    crop = img[y0:y1, x0:x1]
    return cv2.resize(crop, size, interpolation=cv2.INTER_AREA)


# ---------------------------------------------------------------- 01 room
def build_room():
    outdir("room")
    img = read_bgr("dim_room.jpg")
    # 4:3 crop around window + furniture
    img = crop_resize(img, (0, 700, img.shape[1], 700 + int(img.shape[1] * 0.75)), (800, 600))
    save_jpg(img, "room", "00-original.jpg")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    save_jpg(gray, "room", "01-gray.jpg")

    # histogram composite: gray image left, histogram right
    canvas = np.full((600, 800, 3), 12, np.uint8)
    canvas[:, :480] = cv2.cvtColor(cv2.resize(gray, (480, 600)), cv2.COLOR_GRAY2BGR)
    hist = cv2.calcHist([gray], [0], None, [256], [0, 256]).ravel()
    hist = hist / max(1.0, hist.max())
    x0, y0, pw, ph = 505, 80, 270, 420
    cv2.rectangle(canvas, (x0, y0), (x0 + pw, y0 + ph), (40, 60, 90), 1)
    for i in range(256):
        hgt = int(hist[i] * (ph - 10))
        xx = x0 + int(i * pw / 256)
        cv2.line(canvas, (xx, y0 + ph), (xx, y0 + ph - hgt), (208, 213, 103), 1)
    cv2.putText(canvas, "gray histogram 0-255", (x0, y0 - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (220, 225, 235), 1, cv2.LINE_AA)
    cv2.putText(canvas, "0", (x0, y0 + ph + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (170, 180, 195), 1, cv2.LINE_AA)
    cv2.putText(canvas, "255", (x0 + pw - 32, y0 + ph + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (170, 180, 195), 1, cv2.LINE_AA)
    # mark clipped pixels
    dark = int((gray < 8).sum())
    bright = int((gray > 247).sum())
    cv2.putText(canvas, f"dark<8: {dark}", (x0, 545), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (150, 170, 210), 1, cv2.LINE_AA)
    cv2.putText(canvas, f"bright>247: {bright}", (x0, 568), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (150, 170, 210), 1, cv2.LINE_AA)
    save_jpg(canvas, "room", "02-histogram.jpg")

    lo, hi = np.percentile(gray, 2), np.percentile(gray, 98)
    stretched = np.clip((gray.astype(np.float32) - lo) * 255.0 / max(1.0, hi - lo), 0, 255).astype(np.uint8)
    save_jpg(stretched, "room", "03-stretch.jpg")
    eq = cv2.equalizeHist(gray)
    save_jpg(eq, "room", "04-equalize.jpg")
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8)).apply(gray)
    save_jpg(clahe, "room", "05-clahe.jpg")
    print("room: stretch range", round(float(lo), 1), round(float(hi), 1), "dark", dark, "bright", bright)


# ---------------------------------------------------------------- 02 part noise
def build_part_noise():
    outdir("part")
    raw = read_bgr("part_cad.jpg")
    h, w = raw.shape[:2]
    part = crop_resize(raw, (0, int(h * 0.49), w, h), (800, 526))
    save_jpg(part, "part", "00-original.jpg")
    gray = cv2.cvtColor(part, cv2.COLOR_BGR2GRAY)
    rng = np.random.default_rng(20261219)
    noisy = gray.astype(np.float32) + rng.normal(0, 16, gray.shape)
    noisy = np.clip(noisy, 0, 255).astype(np.uint8)
    # salt & pepper 2.5%
    sp = rng.random(gray.shape)
    noisy[sp < 0.0125] = 0
    noisy[sp > 0.9875] = 255
    save_jpg(noisy, "part", "01-noisy.jpg")

    mean = cv2.blur(noisy, (5, 5))
    gauss = cv2.GaussianBlur(noisy, (5, 5), 1.4)
    median = cv2.medianBlur(noisy, 5)
    bilateral = cv2.bilateralFilter(noisy, 7, 55, 55)
    save_jpg(mean, "part", "02-mean.jpg")
    save_jpg(gauss, "part", "03-gaussian.jpg")
    save_jpg(median, "part", "04-median.jpg")
    save_jpg(bilateral, "part", "05-bilateral.jpg")
    save_jpg(median, "part", "06-result.jpg")

    # local zoom comparison strip for diagnosis: noisy patch 3x
    patch = noisy[220:300, 330:430]
    patch = cv2.resize(patch, (400, 320), interpolation=cv2.INTER_NEAREST)
    save_jpg(patch, "part", "01b-zoom.jpg")
    print("part noise done")


# ---------------------------------------------------------------- 03 doc edge
def order_points(pts):
    pts = np.array(pts, dtype=np.float32)
    s = pts.sum(axis=1)
    d = np.diff(pts, axis=1).ravel()
    return np.array([pts[np.argmin(s)], pts[np.argmin(d)], pts[np.argmax(s)], pts[np.argmax(d)]], dtype=np.float32)


def build_doc():
    outdir("doc")
    raw = read_bgr("doc_paper.jpg")
    h, w = raw.shape[:2]
    y0 = int(h * 0.07)
    img = crop_resize(raw, (0, y0, w, y0 + int(w * 0.75)), (800, 600))
    save_jpg(img, "doc", "00-original.jpg")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 1.2)
    save_jpg(blur, "doc", "01-gray-blur.jpg")

    gx = cv2.Sobel(blur, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(blur, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    mag = np.clip(mag / (mag.max() + 1e-6) * 255 * 2.2, 0, 255).astype(np.uint8)
    heat = cv2.applyColorMap(mag, cv2.COLORMAP_INFERNO)
    save_jpg(heat, "doc", "02-gradient.jpg")
    sgx = cv2.Scharr(blur, cv2.CV_32F, 1, 0)
    sgy = cv2.Scharr(blur, cv2.CV_32F, 0, 1)
    smag = cv2.magnitude(sgx, sgy)
    smag = np.clip(smag / (smag.max() + 1e-6) * 255 * 2.2, 0, 255).astype(np.uint8)
    save_jpg(cv2.applyColorMap(smag, cv2.COLORMAP_INFERNO), "doc", "02b-scharr.jpg")

    edges = cv2.Canny(blur, 45, 130)
    save_jpg(edges, "doc", "03-canny.jpg")

    # real paper detection: Otsu -> largest contour -> 4-point polygon
    _, th = cv2.threshold(cv2.GaussianBlur(gray, (9, 9), 0), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    th = cv2.morphologyEx(th, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    contours, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)
    paper = None
    for c in contours[:8]:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4 and cv2.contourArea(c) > 80000:
            paper = approx.reshape(4, 2)
            break
    if paper is None:
        paper = np.array([[160, 100], [660, 100], [700, 500], [100, 500]], np.float32)
    pts = order_points(paper)

    # contour candidates frame
    cand = img.copy()
    for i, c in enumerate(contours[1:8]):
        cv2.drawContours(cand, [c], -1, (120, 120, 120), 1)
        x, y, ww, hh = cv2.boundingRect(c)
        cv2.putText(cand, f"cand {i+2}", (x, max(14, y - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (170, 170, 170), 1, cv2.LINE_AA)
    cv2.drawContours(cand, [paper.reshape(-1, 1, 2).astype(np.int32)], -1, (208, 213, 103), 3)
    save_jpg(cand, "doc", "04-contours.jpg")

    corners = img.copy()
    cv2.polylines(corners, [pts.astype(np.int32).reshape(-1, 1, 2)], True, (208, 213, 103), 3, cv2.LINE_AA)
    for i, (x, y) in enumerate(pts):
        cv2.circle(corners, (int(x), int(y)), 8, (255, 190, 80), -1, cv2.LINE_AA)
        cv2.putText(corners, f"P{i+1}", (int(x) + 10, int(y) - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 220, 120), 2, cv2.LINE_AA)
    save_jpg(corners, "doc", "05-corners.jpg")

    # perspective warp to portrait doc
    ow, oh = 560, 720
    dst = np.array([[0, 0], [ow - 1, 0], [ow - 1, oh - 1], [0, oh - 1]], np.float32)
    M = cv2.getPerspectiveTransform(pts, dst)
    warped = cv2.warpPerspective(img, M, (ow, oh), flags=cv2.INTER_LINEAR)
    save_jpg(warped, "doc", "06-warped.jpg")
    print("doc corners", pts.round(1).tolist(), "contours", len(contours))


# ---------------------------------------------------------------- 04 text threshold
def build_text():
    outdir("text")
    W, H = 800, 600
    page = Image.new("RGB", (W, H), (244, 242, 235))
    d = ImageDraw.Draw(page)
    font_path = r"C:\Windows\Fonts\ARIALUNI.TTF"
    try:
        f_title = ImageFont.truetype(font_path, 30)
        f_body = ImageFont.truetype(font_path, 21)
        f_small = ImageFont.truetype(font_path, 17)
    except Exception:
        f_title = f_body = f_small = ImageFont.load_default()
    d.rectangle((40, 40, W - 40, H - 40), outline=(90, 90, 90), width=2)
    d.text((60, 58), "设备采购合同（节选）", font=f_title, fill=(25, 25, 25))
    d.line((60, 104, W - 60, 104), fill=(60, 60, 60), width=2)
    lines = [
        "甲方：华东精密制造有限公司          乙方：远航自动化设备有限公司",
        "第一条  乙方应按本合同约定的规格、数量与交付时间提供设备。",
        "第二条  设备到货后，甲方应在七个工作日内完成外观与数量验收。",
        "第三条  付款方式：合同签订后支付预付款 30%，验收合格后支付 70%。",
        "第四条  质保期为验收合格之日起十二个月，质保期内免费维修。",
        "第五条  因不可抗力导致延期交付的，双方应协商顺延履行期限。",
        "第六条  本合同一式两份，甲乙双方各执一份，自签字盖章之日起生效。",
        "第七条  未尽事宜由双方另行协商，并签订书面补充协议。",
        "第八条  争议解决：协商不成的，提交合同签订地人民法院管辖。",
    ]
    y = 128
    for i, line in enumerate(lines):
        d.text((60, y), line, font=f_body if i else f_small, fill=(30, 30, 30))
        y += 46
    d.text((60, H - 86), "甲方（盖章）：________________      乙方（盖章）：________________", font=f_small, fill=(40, 40, 40))
    d.text((60, H - 58), "签订日期：2026 年 12 月 19 日", font=f_small, fill=(40, 40, 40))

    arr = np.array(page).astype(np.float32)
    xs = np.linspace(1.18, 0.36, W)[None, :, None]
    # add a soft shadow band in the middle-right
    shadow = 1.0 - 0.16 * np.exp(-((np.arange(W) - 520) / 70.0) ** 2)[None, :, None]
    arr = arr * xs * shadow
    rng = np.random.default_rng(7)
    arr += rng.normal(0, 2.2, arr.shape)
    lit = np.clip(arr, 0, 255).astype(np.uint8)
    bgr = cv2.cvtColor(lit, cv2.COLOR_RGB2BGR)
    save_jpg(bgr, "text", "00-original.jpg")
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    save_jpg(gray, "text", "01-gray.jpg")

    # brightness profile composite
    canvas = np.full((600, 800, 3), 12, np.uint8)
    canvas[:, :480] = cv2.cvtColor(cv2.resize(gray, (480, 600)), cv2.COLOR_GRAY2BGR)
    prof = gray.mean(axis=0)
    x0, y0, pw, ph = 505, 80, 270, 380
    cv2.rectangle(canvas, (x0, y0), (x0 + pw, y0 + ph), (40, 60, 90), 1)
    pts_line = []
    for i in range(0, W, 4):
        xx = x0 + int(i * pw / W)
        yy = y0 + ph - int(prof[i] / 255.0 * ph)
        pts_line.append([xx, yy])
    cv2.polylines(canvas, [np.array(pts_line, np.int32)], False, (208, 213, 103), 2, cv2.LINE_AA)
    cv2.putText(canvas, "column mean brightness", (x0, y0 - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 225, 235), 1, cv2.LINE_AA)
    cv2.putText(canvas, "left", (x0, y0 + ph + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (170, 180, 195), 1, cv2.LINE_AA)
    cv2.putText(canvas, "right", (x0 + pw - 40, y0 + ph + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (170, 180, 195), 1, cv2.LINE_AA)
    save_jpg(canvas, "text", "02-profile.jpg")

    _, fixed = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY_INV)
    otsu_t, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 41, 14)
    save_png(fixed, "text", "03-fixed.png")
    save_png(otsu, "text", "04-otsu.png")
    save_png(adaptive, "text", "05-adaptive.png")
    clean = cv2.morphologyEx(adaptive, cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8))
    save_png(clean, "text", "06-clean.png")
    print("text: otsu T=", round(float(otsu_t), 1), "fixed white ratio", round(float((fixed > 0).mean()), 3), "adaptive", round(float((adaptive > 0).mean()), 3))


# ---------------------------------------------------------------- 05 morphology
def build_morph():
    outdir("mask")
    W, H = 800, 500
    m = np.zeros((H, W), np.uint8)
    # big block with holes
    cv2.rectangle(m, (70, 90), (250, 230), 255, -1)
    cv2.circle(m, (125, 145), 12, 0, -1)
    cv2.circle(m, (195, 185), 9, 0, -1)
    # circle with small hole
    cv2.circle(m, (360, 150), 62, 255, -1)
    cv2.circle(m, (360, 150), 14, 0, -1)
    # broken thin line
    cv2.rectangle(m, (500, 135), (700, 150), 255, -1)
    cv2.rectangle(m, (590, 128), (608, 158), 0, -1)
    # thin stroke (to be destroyed by too-large kernel)
    cv2.rectangle(m, (510, 210), (690, 218), 255, -1)
    # two objects with a narrow gap (closing will merge)
    cv2.rectangle(m, (90, 320), (220, 420), 255, -1)
    cv2.rectangle(m, (228, 320), (360, 420), 255, -1)
    # ring
    cv2.circle(m, (520, 360), 58, 255, -1)
    cv2.circle(m, (520, 360), 26, 0, -1)
    # specks
    rng = np.random.default_rng(11)
    for _ in range(18):
        x = int(rng.integers(40, W - 40)); y = int(rng.integers(40, H - 40))
        if m[y, x] == 0:
            cv2.circle(m, (x, y), int(rng.integers(1, 3)), 255, -1)
    save_png(m, "mask", "00-mask.png")
    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    k13 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    k7 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    opened = cv2.morphologyEx(m, cv2.MORPH_OPEN, k7)
    closed = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k5)
    too_big = cv2.morphologyEx(m, cv2.MORPH_OPEN, k13)
    result = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, k3)
    save_png(opened, "mask", "01-open.png")
    save_png(closed, "mask", "02-close.png")
    save_png(too_big, "mask", "03-too-big.png")
    save_png(result, "mask", "04-result.png")
    print("morph: specks", int(cv2.connectedComponents(m)[0] - 1), "after open", int(cv2.connectedComponents(opened)[0] - 1))


# ---------------------------------------------------------------- 06 components
def build_components():
    outdir("parts")
    W, H = 800, 500
    m = np.zeros((H, W), np.uint8)
    cv2.circle(m, (120, 140), 48, 255, -1)
    cv2.rectangle(m, (220, 92), (330, 188), 255, -1)
    cv2.circle(m, (450, 140), 52, 255, -1)
    cv2.circle(m, (450, 140), 24, 0, -1)  # ring hole
    pts = np.array([[620, 85], [700, 120], [680, 190], [600, 195], [570, 130]], np.int32)
    cv2.fillPoly(m, [pts], 255)
    # touching pair (overlap)
    cv2.circle(m, (160, 350), 48, 255, -1)
    cv2.circle(m, (245, 350), 48, 255, -1)
    # rectangle with hole
    cv2.rectangle(m, (360, 305), (500, 405), 255, -1)
    cv2.circle(m, (430, 355), 18, 0, -1)
    # circle
    cv2.circle(m, (640, 355), 46, 255, -1)
    # specks
    for (x, y, r) in [(55, 450, 3), (310, 450, 3), (545, 455, 3), (735, 445, 3), (300, 60, 3)]:
        cv2.circle(m, (x, y), r, 255, -1)
    save_png(m, "parts", "00-mask.png")

    n, labels, stats, cents = cv2.connectedComponentsWithStats(m, connectivity=8)
    rng = np.random.default_rng(5)
    palette = [(90, 190, 255), (110, 230, 160), (255, 180, 110), (190, 140, 255), (255, 130, 180), (120, 220, 230), (240, 210, 120), (160, 200, 255), (200, 160, 120), (150, 150, 150)]
    lab = np.zeros((H, W, 3), np.uint8)
    for i in range(1, n):
        col = palette[(i - 1) % len(palette)]
        lab[labels == i] = col
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        cx, cy = int(cents[i][0]), int(cents[i][1])
        cv2.putText(lab, str(i), (cx - 8, cy + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (10, 15, 25), 2, cv2.LINE_AA)
    save_png(lab, "parts", "01-labels.png")

    # stats frame: labels + bbox + area
    st = lab.copy()
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        cv2.rectangle(st, (x, y), (x + w - 1, y + h - 1), (200, 220, 245), 1)
        cv2.putText(st, f"#{i} A={a}", (x, max(12, y - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (220, 230, 245), 1, cv2.LINE_AA)
    save_png(st, "parts", "02-stats.png")

    # filtered: keep area >= 400
    flt = np.zeros((H, W, 3), np.uint8)
    keep = [i for i in range(1, n) if stats[i][4] >= 400]
    for i in range(1, n):
        if i in keep:
            flt[labels == i] = palette[(i - 1) % len(palette)]
        else:
            flt[labels == i] = (70, 70, 78)
    cv2.putText(flt, f"area >= 400: {len(keep)} regions", (20, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (220, 230, 245), 2, cv2.LINE_AA)
    save_png(flt, "parts", "03-filtered.png")

    # contours
    cont, hier = cv2.findContours(m, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    cf = np.zeros((H, W, 3), np.uint8)
    cv2.drawContours(cf, cont, -1, (208, 213, 103), 2)
    for c in cont:
        if cv2.contourArea(c) > 400:
            x, y, w, h = cv2.boundingRect(c)
            cv2.rectangle(cf, (x, y), (x + w, y + h), (120, 150, 190), 1)
    save_png(cf, "parts", "04-contours.png")

    # final measure
    fm = np.zeros((H, W, 3), np.uint8)
    fm[labels > 0] = (45, 55, 72)
    idx = 0
    for i in keep:
        idx += 1
        mask_i = (labels == i).astype(np.uint8) * 255
        cs, _ = cv2.findContours(mask_i, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        c = max(cs, key=cv2.contourArea)
        cv2.drawContours(fm, [c], -1, (208, 213, 103), 2)
        rect = cv2.minAreaRect(c)
        box = cv2.boxPoints(rect).astype(np.int32)
        cv2.polylines(fm, [box], True, (255, 190, 80), 2, cv2.LINE_AA)
        x, y, w, h, a = stats[i]
        cv2.putText(fm, f"#{idx}", (x, max(14, y - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 220, 130), 2, cv2.LINE_AA)
    save_png(fm, "parts", "05-measure.png")
    print("parts components", n - 1, "kept", len(keep), "areas", [int(stats[i][4]) for i in range(1, n)])


# ---------------------------------------------------------------- 07 road hough
def build_road():
    outdir("road")
    raw = read_bgr("road.jpg")
    im = Image.fromarray(cv2.cvtColor(raw, cv2.COLOR_BGR2RGB)).rotate(-90, expand=True)
    im = im.crop((0, 0, im.width, int(im.width * 0.75))).resize((800, 600), Image.LANCZOS)
    img = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    save_jpg(img, "road", "00-original.jpg")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 1.2)
    h, w = gray.shape
    roi_pts = np.array([[int(0.02 * w), int(0.98 * h)], [int(0.98 * w), int(0.98 * h)],
                        [int(0.64 * w), int(0.53 * h)], [int(0.36 * w), int(0.53 * h)]], np.int32)
    mask = np.zeros((h, w), np.uint8)
    cv2.fillPoly(mask, [roi_pts], 255)
    roi_img = img.copy()
    dark = (roi_img * 0.28).astype(np.uint8)
    roi_img = np.where(mask[..., None] > 0, roi_img, dark)
    cv2.polylines(roi_img, [roi_pts], True, (208, 213, 103), 2, cv2.LINE_AA)
    save_jpg(roi_img, "road", "01-roi.jpg")
    masked_gray = cv2.bitwise_and(blur, blur, mask=mask)
    save_jpg(masked_gray, "road", "02-gray-blur.jpg")
    edges = cv2.Canny(blur, 50, 140)
    edges = cv2.bitwise_and(edges, edges, mask=mask)
    save_jpg(edges, "road", "03-canny.jpg")
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=30, minLineLength=35, maxLineGap=12)
    cand = img.copy()
    left, right = [], []
    if lines is not None:
        for l in lines.reshape(-1, 4):
            x1, y1, x2, y2 = map(int, l)
            cv2.line(cand, (x1, y1), (x2, y2), (80, 210, 255), 1, cv2.LINE_AA)
            if x1 > x2:
                x1, y1, x2, y2 = x2, y2, x1, y1
            dx, dy = x2 - x1, y2 - y1
            if abs(dx) < 8:
                continue
            slope = dy / dx
            length = math.hypot(dx, dy)
            if length < 40:
                continue
            midx = (x1 + x2) / 2.0
            if -2.4 < slope < -0.55 and midx < w * 0.55:
                left.append((x1, y1, x2, y2, length))
            elif 0.50 < slope < 1.7 and midx > w * 0.50:
                right.append((x1, y1, x2, y2, length))
    save_jpg(cand, "road", "04-hough.jpg")
    res = img.copy()
    for x1, y1, x2, y2, ln in sorted(left, key=lambda v: -v[4])[:6]:
        cv2.line(res, (x1, y1), (x2, y2), (120, 230, 140), 3, cv2.LINE_AA)
    for x1, y1, x2, y2, ln in sorted(right, key=lambda v: -v[4])[:6]:
        cv2.line(res, (x1, y1), (x2, y2), (255, 190, 80), 3, cv2.LINE_AA)
    cv2.putText(res, "left lane candidates", (20, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (120, 230, 140), 2, cv2.LINE_AA)
    cv2.putText(res, "right lane candidates", (20, 62), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 190, 80), 2, cv2.LINE_AA)
    save_jpg(res, "road", "05-lanes.jpg")
    print("road: lines", 0 if lines is None else len(lines), "left", len(left), "right", len(right))


# ---------------------------------------------------------------- 08 UI template
def build_ui():
    outdir("ui")
    W, H = 960, 600
    im = Image.new("RGB", (W, H), (244, 246, 250))
    d = ImageDraw.Draw(im)
    # sidebar
    d.rectangle((0, 0, 190, H), fill=(28, 36, 52))
    d.rectangle((0, 0, W, 56), fill=(255, 255, 255))
    d.line((0, 56, W, 56), fill=(220, 225, 232), width=2)
    d.rectangle((0, 0, 190, 56), fill=(22, 30, 44))
    d.text((22, 18), "WORKBENCH", fill=(235, 240, 248), font=ImageFont.truetype(r"C:\Windows\Fonts\ARIALBD.TTF", 16))
    for i, label in enumerate(["Overview", "Devices", "Tasks", "Reports", "Settings"]):
        y = 86 + i * 46
        d.rectangle((14, y, 176, y + 34), fill=(40, 52, 74) if i == 1 else (28, 36, 52), outline=(52, 66, 92))
        d.text((30, y + 8), label, fill=(210, 220, 235), font=ImageFont.truetype(r"C:\Windows\Fonts\ARIAL.TTF", 15))
    d.text((220, 16), "Device Overview", fill=(30, 40, 55), font=ImageFont.truetype(r"C:\Windows\Fonts\ARIALBD.TTF", 20))
    # cards with a distinctive orange target icon repeated
    def target_icon(x, y, s=56):
        cx, cy = x + s // 2, y + s // 2
        d.rounded_rectangle((x, y, x + s, y + s), radius=12, fill=(236, 120, 44))
        d.ellipse((cx - 17, cy - 17, cx + 17, cy + 17), outline=(255, 255, 255), width=4)
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(255, 255, 255))
        d.line((cx, cy - 24, cx, cy - 15), fill=(255, 255, 255), width=3)
        d.line((cx, cy + 15, cx, cy + 24), fill=(255, 255, 255), width=3)
        d.line((cx - 24, cy, cx - 15, cy), fill=(255, 255, 255), width=3)
        d.line((cx + 15, cy, cx + 24, cy), fill=(255, 255, 255), width=3)

    def other_icon(x, y, s=56, color=(52, 120, 210), kind=0):
        cx, cy = x + s // 2, y + s // 2
        d.rounded_rectangle((x, y, x + s, y + s), radius=12, fill=color)
        if kind == 0:
            d.rectangle((cx - 14, cy - 4, cx + 14, cy + 12), fill=(255, 255, 255))
            d.ellipse((cx - 6, cy - 14, cx + 6, cy - 2), fill=(255, 255, 255))
        elif kind == 1:
            d.polygon([(cx, cy - 16), (cx + 16, cy + 12), (cx - 16, cy + 12)], fill=(255, 255, 255))
        else:
            d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), outline=(255, 255, 255), width=4)
            d.line((cx - 14, cy + 14, cx + 14, cy - 14), fill=(255, 255, 255), width=4)

    cards = [(220, 90), (430, 90), (640, 90), (220, 300), (430, 300), (640, 300)]
    icons = []
    for i, (x, y) in enumerate(cards):
        d.rounded_rectangle((x, y, x + 180, y + 170), radius=14, fill=(255, 255, 255), outline=(218, 224, 232), width=2)
        if i in (0, 2, 3, 5):
            target_icon(x + 16, y + 16)
            icons.append((x + 16, y + 16))
        else:
            other_icon(x + 16, y + 16, color=(52, 120, 210) if i == 1 else (72, 150, 120), kind=i % 3)
        d.text((x + 16, y + 88), f"Station {chr(65 + i)}", fill=(35, 45, 60), font=ImageFont.truetype(r"C:\Windows\Fonts\ARIALBD.TTF", 16))
        d.text((x + 16, y + 114), "status: online" if i != 4 else "status: idle", fill=(110, 120, 135), font=ImageFont.truetype(r"C:\Windows\Fonts\ARIAL.TTF", 13))
        d.rectangle((x + 16, y + 138, x + 164, y + 146), fill=(228, 233, 240))
        d.rectangle((x + 16, y + 138, x + 16 + int(148 * (0.4 + 0.1 * i)), y + 146), fill=(76, 150, 230))
    # bottom toolbar with one more target icon
    d.rectangle((220, 510, 920, 574), fill=(255, 255, 255), outline=(218, 224, 232), width=2)
    target_icon(238, 514)
    icons.append((238, 514))
    d.text((312, 530), "Quick actions: locate station / inspect / export report", fill=(80, 92, 110), font=ImageFont.truetype(r"C:\Windows\Fonts\ARIAL.TTF", 15))
    arr = np.array(im)
    bgr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    save_jpg(bgr, "ui", "00-screen.jpg", maxw=960)

    # template crop from first card icon
    tx, ty, ts = icons[0][0], icons[0][1], 56
    tpl = bgr[ty:ty + ts, tx:tx + ts]
    big = cv2.resize(tpl, (224, 224), interpolation=cv2.INTER_NEAREST)
    tcan = np.full((260, 260, 3), 12, np.uint8)
    tcan[18:242, 18:242] = big
    cv2.rectangle(tcan, (18, 18), (241, 241), (208, 213, 103), 2)
    cv2.putText(tcan, "56x56 template (x4)", (18, 254), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (170, 180, 195), 1, cv2.LINE_AA)
    save_png(tcan, "ui", "01-template.png", maxw=260)
    tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
    screen_gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    resp = cv2.matchTemplate(screen_gray, tpl_gray, cv2.TM_CCOEFF_NORMED)
    # response heatmap resized to screen
    rn = cv2.normalize(resp, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    heat = cv2.applyColorMap(cv2.resize(rn, (bgr.shape[1], bgr.shape[0]), interpolation=cv2.INTER_NEAREST), cv2.COLORMAP_TURBO)
    overlay = cv2.addWeighted(bgr, 0.45, heat, 0.55, 0)
    cv2.rectangle(overlay, (tx, ty), (tx + ts, ty + ts), (208, 213, 103), 2)
    cv2.putText(overlay, "response map (CCOEFF_NORMED)", (220, 86), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2, cv2.LINE_AA)
    save_jpg(overlay, "ui", "02-response.jpg", maxw=960)

    # peak
    minv, maxv, minl, maxl = cv2.minMaxLoc(resp)
    peak = bgr.copy()
    cv2.rectangle(peak, (maxl[0], maxl[1]), (maxl[0] + ts, maxl[1] + ts), (80, 230, 140), 3)
    cv2.putText(peak, f"peak score={maxv:.3f}", (maxl[0] + 4, maxl[1] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (30, 140, 80), 2, cv2.LINE_AA)
    save_jpg(peak, "ui", "03-peak.jpg", maxw=960)

    # threshold candidates (raw) and NMS
    ys, xs = np.where(resp >= 0.80)
    cands = sorted([(float(resp[y, x]), int(x), int(y)) for y, x in zip(ys, xs)], reverse=True)
    picked = []
    for score, x, y in cands:
        if all(abs(x - px) > ts * 0.5 or abs(y - py) > ts * 0.5 for _, px, py in picked):
            picked.append((score, x, y))
    rawf = bgr.copy()
    for score, x, y in cands[:60]:
        cv2.rectangle(rawf, (x, y), (x + ts, y + ts), (60, 120, 240), 1)
    cv2.putText(rawf, f"raw pixels above 0.80: {len(cands)}", (220, 86), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (60, 100, 210), 2, cv2.LINE_AA)
    save_jpg(rawf, "ui", "04-candidates.jpg", maxw=960)
    final = bgr.copy()
    for score, x, y in picked:
        cv2.rectangle(final, (x, y), (x + ts, y + ts), (80, 230, 140), 3)
        cv2.putText(final, f"{score:.2f}", (x, y - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (30, 140, 80), 2, cv2.LINE_AA)
    cv2.putText(final, f"NMS matches: {len(picked)}", (220, 86), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (30, 140, 80), 2, cv2.LINE_AA)
    save_jpg(final, "ui", "05-result.jpg", maxw=960)
    print("ui: template at", (tx, ty), "peak", round(float(maxv), 3), "raw", len(cands), "picked", len(picked))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build_room()
    build_part_noise()
    build_doc()
    build_text()
    build_morph()
    build_components()
    build_road()
    build_ui()
    print("ALL DONE")
