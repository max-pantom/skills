#!/usr/bin/env python3
"""[02] scene-decode helper: turns one reference image into measurable evidence.

Usage:  python analyze.py <image> <out_dir> [--k 8] [--grid 3] [--crop x0,y0,x1,y1]
Needs:  pillow, numpy  (pip install pillow numpy)

Writes into <out_dir>:
  grid/<A1..C3>.png   zoomed crops (2x) so small details get seen
  value.png           grayscale (value structure)
  value-5.png         5-level posterized value (light/shadow grouping)
  squint.png          heavy blur (composition / first read)
  edges.png           edge map (where detail density lives)
  palette.png         swatch board: color, hex, coverage %, role guess (rows marked accent* = accent pass)
  report.json         numbers: palette, value histogram, saturation, warm/cool, detail density per cell
Prints one summary block. Errors print as: [SKILL 02 scene-decode] Exxx ...
"""
import sys, os, json, argparse

def die(code, msg, fix):
    print(f"[SKILL 02 scene-decode] {code} {msg} -> {fix}")
    sys.exit(1)

try:
    import numpy as np
    from PIL import Image, ImageFilter, ImageDraw, ImageOps
except ImportError:
    die("E03", "pillow/numpy missing", "run: python3 -m venv /tmp/sdv && /tmp/sdv/bin/pip install pillow numpy, then use /tmp/sdv/bin/python")

ap = argparse.ArgumentParser()
ap.add_argument("image"); ap.add_argument("out")
ap.add_argument("--k", type=int, default=8); ap.add_argument("--grid", type=int, default=3)
ap.add_argument("--crop", default="", help="x0,y0,x1,y1 in pixels: analyze only this panel (use for boards/sheets)")
a = ap.parse_args()

if not os.path.isfile(a.image):
    die("E01", f"image not found: {a.image}", "check the path; ask the user to re-attach the image")
try:
    img = Image.open(a.image).convert("RGB")
except Exception as e:
    die("E02", f"cannot open image ({e})", "convert it to PNG/JPG (macOS: sips -s format png in.webp --out in.png) and retry")

if a.crop:
    try:
        box = tuple(int(v) for v in a.crop.split(","))
        assert len(box) == 4 and box[0] < box[2] <= img.width and box[1] < box[3] <= img.height
    except Exception:
        die("E05", f"bad --crop '{a.crop}' for image {img.width}x{img.height}", "pass x0,y0,x1,y1 inside the image bounds")
    img = img.crop(box)
W, H = img.size
os.makedirs(os.path.join(a.out, "grid"), exist_ok=True)
low_res = min(W, H) < 400

# ---- grid crops ----
rows = "ABCDEFGHI"[: a.grid]
cell_detail = {}
edges = img.convert("L").filter(ImageFilter.FIND_EDGES)
earr = np.asarray(edges, dtype=np.float32)
for r, R in enumerate(rows):
    for c in range(a.grid):
        box = (c * W // a.grid, r * H // a.grid, (c + 1) * W // a.grid, (r + 1) * H // a.grid)
        crop = img.crop(box)
        crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS).save(os.path.join(a.out, "grid", f"{R}{c+1}.png"))
        cell_detail[f"{R}{c+1}"] = round(float(earr[box[1]:box[3], box[0]:box[2]].mean()), 1)

# ---- value / squint / edges ----
gray = img.convert("L")
gray.save(os.path.join(a.out, "value.png"))
ImageOps.posterize(gray, 3).save(os.path.join(a.out, "value-5.png"))  # 3 bits ~ coarse bands
img.filter(ImageFilter.GaussianBlur(max(W, H) / 60)).save(os.path.join(a.out, "squint.png"))
ImageOps.autocontrast(edges).save(os.path.join(a.out, "edges.png"))

# ---- palette (numpy k-means on a downsample) ----
small = img.copy(); small.thumbnail((220, 220))
px = np.asarray(small, dtype=np.float32).reshape(-1, 3)
rng = np.random.default_rng(0)
k = max(2, min(a.k, 16))
cent = px[rng.choice(len(px), k, replace=False)]
for _ in range(25):
    d = ((px[:, None, :] - cent[None]) ** 2).sum(-1)
    lab = d.argmin(1)
    for i in range(k):
        m = px[lab == i]
        if len(m): cent[i] = m.mean(0)
counts = np.bincount(lab, minlength=k) / len(px)

def hsv(rgb):
    r, g, b = [x / 255 for x in rgb]; mx, mn = max(r, g, b), min(r, g, b)
    s = 0 if mx == 0 else (mx - mn) / mx
    if mx == mn: h = 0
    elif mx == r: h = (60 * ((g - b) / (mx - mn)) + 360) % 360
    elif mx == g: h = 60 * ((b - r) / (mx - mn)) + 120
    else: h = 60 * ((r - g) / (mx - mn)) + 240
    return round(h), round(s, 2), round(mx, 2)

pal = []
for i in np.argsort(-counts):
    rgb = [int(v) for v in cent[i]]; h, s, v = hsv(rgb)
    pal.append({"hex": "#%02x%02x%02x" % tuple(rgb), "coverage": round(float(counts[i]) * 100, 1), "h": h, "s": s, "v": v})
# role guess: biggest = base, high sat & small = accent, darkest = shadow, brightest = highlight
for p in pal: p["role"] = ""
pal[0]["role"] = "base"
min(pal, key=lambda p: p["v"])["role"] += " shadow"
max(pal, key=lambda p: p["v"])["role"] += " highlight"
for p in pal:
    if p["s"] >= 0.45 and p["coverage"] < 12: p["role"] += " accent"
for p in pal: p["role"] = p["role"].strip() or "support"

# accent pass: k-means averages away small saturated colors (neon, hazard, UI). Cluster them separately.
apx = np.asarray(small, dtype=np.float32).reshape(-1, 3)
amx, amn = apx.max(1), apx.min(1)
asat = np.where(amx > 0, (amx - amn) / np.maximum(amx, 1), 0)
hot = apx[(asat > 0.55) & (amx > 110)]
accents = []
if len(hot) >= 20:
    ka = min(4, len(hot) // 5)
    ac = hot[rng.choice(len(hot), ka, replace=False)]
    for _ in range(20):
        al = ((hot[:, None, :] - ac[None]) ** 2).sum(-1).argmin(1)
        for i in range(ka):
            m = hot[al == i]
            if len(m): ac[i] = m.mean(0)
    ah = np.bincount(al, minlength=ka) / len(apx)
    for i in np.argsort(-ah):
        rgb = [int(v) for v in ac[i]]; h, s_, v = hsv(rgb)
        accents.append({"hex": "#%02x%02x%02x" % tuple(rgb), "coverage": round(float(ah[i]) * 100, 1), "h": h, "s": s_, "v": v, "role": "accent*"})

# swatch board
board = pal + accents
sw = Image.new("RGB", (900, 70 * len(board)), "white"); dr = ImageDraw.Draw(sw)
for i, p in enumerate(board):
    dr.rectangle([0, i * 70, 160, i * 70 + 69], fill=p["hex"])
    dr.rectangle([170, i * 70 + 20, 170 + int(p["coverage"] * 6), i * 70 + 50], fill=p["hex"], outline="black")
    dr.text((560, i * 70 + 28), f'{p["hex"]}  {p["coverage"]}%  h{p["h"]} s{p["s"]} v{p["v"]}  {p["role"]}', fill="black")
sw.save(os.path.join(a.out, "palette.png"))

# ---- global stats ----
garr = np.asarray(gray, dtype=np.float32) / 255
hist = np.histogram(garr, bins=5, range=(0, 1))[0] / garr.size
arr = np.asarray(small, dtype=np.float32)
mx, mn = arr.max(-1), arr.min(-1)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
warm = float(((arr[..., 0] > arr[..., 2] + 10)).mean()); cool = float(((arr[..., 2] > arr[..., 0] + 10)).mean())
key = "high-key" if garr.mean() > 0.6 else "low-key" if garr.mean() < 0.35 else "mid-key"
rep = {
    "image": os.path.basename(a.image), "size": [W, H], "low_res_warning": low_res,
    "value": {"mean": round(float(garr.mean()), 2), "key": key,
              "histogram_5_bands_dark_to_light_pct": [round(float(x) * 100, 1) for x in hist],
              "contrast_p95_minus_p5": round(float(np.percentile(garr, 95) - np.percentile(garr, 5)), 2)},
    "saturation": {"mean": round(float(sat.mean()), 2), "pct_above_0.5": round(float((sat > 0.5).mean()) * 100, 1)},
    "temperature": {"warm_pct": round(warm * 100, 1), "cool_pct": round(cool * 100, 1)},
    "palette": pal, "accents": accents,
    "detail_density_by_cell": cell_detail,
    "busiest_cell": max(cell_detail, key=cell_detail.get), "calmest_cell": min(cell_detail, key=cell_detail.get),
}
json.dump(rep, open(os.path.join(a.out, "report.json"), "w"), indent=2)

print(f"== scene-decode analysis: {os.path.basename(a.image)} {W}x{H}")
if low_res:
    print(f"[SKILL 02 scene-decode] E04 low resolution ({W}x{H}) -> small-detail claims must be tagged [inferred]; ask for a larger image if detail matters")
print(f"value: {key}, mean {rep['value']['mean']}, contrast {rep['value']['contrast_p95_minus_p5']}, bands {rep['value']['histogram_5_bands_dark_to_light_pct']}")
print(f"saturation mean {rep['saturation']['mean']}, >0.5: {rep['saturation']['pct_above_0.5']}%  | warm {rep['temperature']['warm_pct']}% cool {rep['temperature']['cool_pct']}%")
print("palette: " + ", ".join(f'{p["hex"]} {p["coverage"]}% ({p["role"]})' for p in pal))
print("accents (saturated, measured separately): " + (", ".join(f'{p["hex"]} {p["coverage"]}%' for p in accents) or "none"))
print(f"detail: busiest {rep['busiest_cell']}, calmest {rep['calmest_cell']}")
print(f"wrote: {a.out}/ grid/ value.png value-5.png squint.png edges.png palette.png report.json")
