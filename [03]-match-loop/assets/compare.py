#!/usr/bin/env python3
"""[03] match-loop scorer: compares a build screenshot against the reference and scores the match.

  python compare.py score <ref> <build> <out_dir> [--tokens tokens.json] [--ref-crop x0,y0,x1,y1]
                          [--round N] [--log rounds/log.csv] [--note "what changed"] [--exit-code]
  python compare.py strip <rounds_dir> <out.png>      progress strip of every round's side-by-side

Needs pillow + numpy. Errors print as: [SKILL 03 match-loop] Exxx <message> -> <what to do>

Scores (0-100, higher = closer). A category passes at its threshold; the round PASSES only if all pass.
  composition  where the big light/dark masses sit (12x9 brightness grid, cell error)      >= 80
  value        5-band light/dark histogram; fails if any band is off by more than 10 points >= 85
  palette      target colors (tokens.json palette, else ref palette) found in the build      >= 75
  accent       accent coverage within the rule (tokens accent max_pct, else ref coverage x2) pass/fail
  focal        brightest mass in the same place as the ref (squint centroid distance)       >= 80
  detail       edge density per tile vs ref (catches blurry or empty builds)              >= 70
NUMBERS ARE NOT ENOUGH: graphics/text, small props, user ideas, and feel need the visual review in the skill.
Deliberate differences (user ideas that change the look on purpose) go in tokens.json:
  "match": {"skip": ["value"], "thresholds": {"palette": 60}, "reason": "U2 underwater fog"}
Fix order when several fail: composition, focal, value, palette, accent, detail.
"""
import sys, os, json, csv, argparse, glob

def die(code, msg, fix):
    print(f"[SKILL 03 match-loop] {code} {msg} -> {fix}"); sys.exit(1)

try:
    import numpy as np
    from PIL import Image, ImageFilter, ImageDraw
except ImportError:
    die("E03", "pillow/numpy missing", "python3 -m venv /tmp/sdv && /tmp/sdv/bin/pip install pillow numpy; run with /tmp/sdv/bin/python")

TH = {"composition": 80, "value": 85, "palette": 75, "focal": 80, "detail": 70}
W = 480  # analysis width

def load(p, crop=None):
    if not os.path.isfile(p): die("E01", f"image not found: {p}", "check the path; the build screenshot must exist before scoring")
    try: im = Image.open(p).convert("RGB")
    except Exception as e: die("E02", f"cannot open {p} ({e})", "save the screenshot as PNG and retry")
    if crop:
        b = tuple(int(v) for v in crop.split(","))
        if len(b) != 4 or not (b[0] < b[2] <= im.width and b[1] < b[3] <= im.height):
            die("E05", f"bad --ref-crop {crop} for {im.width}x{im.height}", "use the same crop as the [02] decode")
        im = im.crop(b)
    return im

def to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def hex2rgb(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)

def kmeans(px, k, it=20):
    rng = np.random.default_rng(0); c = px[rng.choice(len(px), k, replace=False)].copy()
    for _ in range(it):
        lab = ((px[:, None] - c[None]) ** 2).sum(-1).argmin(1)
        for i in range(k):
            m = px[lab == i]
            if len(m): c[i] = m.mean(0)
    return c, np.bincount(lab, minlength=k) / len(px)

def ssim(a, b):
    a, b = a.astype(np.float64), b.astype(np.float64)
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    ma, mb = a.mean(), b.mean(); va, vb = a.var(), b.var(); cov = ((a - ma) * (b - mb)).mean()
    return ((2 * ma * mb + C1) * (2 * cov + C2)) / ((ma ** 2 + mb ** 2 + C1) * (va + vb + C2))

def score(a):
    ref = load(a.ref, a.ref_crop); bld = load(a.build)
    ra, ba = ref.width / ref.height, bld.width / bld.height
    if abs(ra - ba) / ra > 0.05:
        die("E06", f"aspect ratio differs (ref {ra:.2f}, build {ba:.2f})", f"screenshot the build at the ref aspect, e.g. {round(1080 * ra)}x1080")
    H = round(W / ra); ref = ref.resize((W, H), Image.LANCZOS); bld = bld.resize((W, H), Image.LANCZOS)
    os.makedirs(a.out, exist_ok=True)
    tok = json.load(open(a.tokens)) if a.tokens else {}
    if a.tokens and not tok.get("palette"): die("E07", "tokens.json has no palette", "re-run [02] Part 2 step 13 or omit --tokens")

    # composition: tiled SSIM on blurred grayscale (8x8 tiles), mean
    rb = np.asarray(ref.convert("L").filter(ImageFilter.GaussianBlur(W / 60)))
    bb = np.asarray(bld.convert("L").filter(ImageFilter.GaussianBlur(W / 60)))
    # composition = where the big light/dark masses sit: 12x9 grid of mean brightness, compared cell by cell
    def mass(g): return np.array([[g[np.ix_(ys, xs)].mean() for xs in np.array_split(np.arange(W), 12)] for ys in np.array_split(np.arange(H), 9)]) / 255
    mad = float(np.abs(mass(rb) - mass(bb)).mean())
    comp = max(0.0, 100 - mad * 400)  # mean cell error 0.05 -> 80

    # value bands
    rg = np.asarray(ref.convert("L")) / 255; bg = np.asarray(bld.convert("L")) / 255
    rh = [float(x) for x in np.histogram(rg, 5, (0, 1))[0] / rg.size * 100]; bh = [float(x) for x in np.histogram(bg, 5, (0, 1))[0] / bg.size * 100]
    rh, bh = np.array(rh), np.array(bh)
    band_off = np.abs(rh - bh); val = max(0.0, 100 - band_off.sum() / 2)
    val_fail_band = bool((band_off > 10).any())

    # palette: each target color (coverage>=3%) must exist in build within deltaE
    bpx = np.asarray(bld.resize((160, round(160 / ra))), dtype=np.float64).reshape(-1, 3)
    bcent, bcov = kmeans(bpx, 10); blab = to_lab(bcent)
    if tok.get("palette"): targets = [(p["hex"], p.get("coverage_pct", 5), p.get("role", "")) for p in tok["palette"]]
    else:
        rpx = np.asarray(ref.resize((160, round(160 / ra))), dtype=np.float64).reshape(-1, 3)
        rc, rcv = kmeans(rpx, 8)
        targets = [("#%02x%02x%02x" % tuple(int(v) for v in c), float(cv) * 100, "") for c, cv in zip(rc, rcv)]
    rows = []; tot = 0; wsum = 0
    for hx, cov, role in targets:
        if cov < 3 and "accent" not in role: continue
        d = float(np.sqrt(((blab - to_lab(hex2rgb(hx))) ** 2).sum(-1)).min())
        s = max(0.0, 100 - d * 3)  # deltaE 0 -> 100, deltaE ~8 -> 76, deltaE 33 -> 0
        w = max(cov, 3); rows.append({"hex": hx, "role": role, "deltaE": round(d, 1), "score": round(s)}); tot += s * w; wsum += w
    pal = tot / wsum if wsum else 0

    # accent coverage
    acc_hex = [p["hex"] for p in tok.get("palette", []) if "accent" in p.get("role", "")]
    accent = {"checked": bool(acc_hex)}
    if acc_hex:
        blab_full = to_lab(np.asarray(bld, dtype=np.float64))
        near = np.zeros(blab_full.shape[:2], bool)
        for hx in acc_hex: near |= np.sqrt(((blab_full - to_lab(hex2rgb(hx))) ** 2).sum(-1)) < 15
        cov = float(near.mean() * 100)
        mx = tok.get("accent_max_pct") or max(sum(p.get("coverage_pct", 0) for p in tok["palette"] if "accent" in p.get("role", "")) * 2, 3)
        accent.update({"coverage_pct": round(cov, 1), "max_pct": round(mx, 1), "pass": 0.2 <= cov <= mx})

    # focal: centroid of brightest 8% in squint
    def cen(g):
        t = np.percentile(g, 92); ys, xs = np.nonzero(g >= t); return np.array([xs.mean() / W, ys.mean() / H])
    fd = float(np.linalg.norm(cen(rb) - cen(bb))); foc = max(0.0, 100 - fd * 250)

    # detail: edge density per tile (catches blurry/empty builds that squint-match)
    re_ = np.asarray(ref.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.float64)
    be_ = np.asarray(bld.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.float64)
    dts = []
    for ys in np.array_split(np.arange(H), 6):
        for xs in np.array_split(np.arange(W), 8):
            x, y = re_[np.ix_(ys, xs)].mean() + 1, be_[np.ix_(ys, xs)].mean() + 1
            dts.append(min(x, y) / max(x, y))
    det = float(np.mean(dts)) * 100

    sc = {"composition": round(comp), "value": round(val), "palette": round(pal), "focal": round(foc), "detail": round(det)}
    # deliberate differences from the user's ideas: tokens.json "match": {"skip": [...], "thresholds": {...}, "reason": "..."}
    m = tok.get("match", {}); skip = set(m.get("skip", []))
    th = dict(TH); th.update({k: v for k, v in m.get("thresholds", {}).items() if k in TH})
    passed = {k: sc[k] >= th[k] for k in sc if k not in skip}
    if val_fail_band and "value" not in skip and "value" not in m.get("thresholds", {}): passed["value"] = False
    if accent["checked"] and "accent" not in skip: passed["accent"] = accent["pass"]
    total = round(np.mean([sc[k] for k in sc if k not in skip] or [0]))
    ok = all(passed.values())
    # fix order: big things first (no point polishing color while the silhouette is wrong)
    worst = next((k for k in ["composition", "focal", "value", "palette", "accent", "detail"] if passed.get(k) is False), None)

    # visuals: side-by-side, squint side-by-side, value diff heatmap
    sbs = Image.new("RGB", (W * 2 + 10, H + 28), "white"); sbs.paste(ref, (0, 28)); sbs.paste(bld, (W + 10, 28))
    d = ImageDraw.Draw(sbs); d.text((6, 8), "REF (target)", fill="black"); d.text((W + 16, 8), f"BUILD  total {total}  {'PASS' if ok else 'fix: ' + str(worst)}", fill="black")
    sbs.save(os.path.join(a.out, "side-by-side.png"))
    sq = Image.new("L", (W * 2 + 10, H), 255); sq.paste(Image.fromarray(rb), (0, 0)); sq.paste(Image.fromarray(bb), (W + 10, 0)); sq.save(os.path.join(a.out, "squint-side-by-side.png"))
    diff = np.clip(np.abs(rg - bg) * 255 * 2, 0, 255).astype(np.uint8)
    hm = np.stack([diff, np.zeros_like(diff), 255 - diff], -1); Image.fromarray(hm).save(os.path.join(a.out, "value-diff.png"))

    res = {"round": a.round, "scores": sc, "thresholds": th, "skipped": sorted(skip), "passed": passed, "total": total, "PASS": ok,
           "fix_next": worst, "value_bands_ref": [round(float(x), 1) for x in rh], "value_bands_build": [round(float(x), 1) for x in bh],
           "palette_targets": rows, "accent": accent, "focal_offset": round(fd, 3), "note": a.note}
    json.dump(res, open(os.path.join(a.out, "score.json"), "w"), indent=2)
    if a.log:
        new = not os.path.exists(a.log)
        with open(a.log, "a", newline="") as f:
            w = csv.writer(f)
            if new: w.writerow(["round", "total", "composition", "value", "palette", "focal", "detail", "accent", "PASS", "fix_next", "note"])
            w.writerow([a.round, total, sc["composition"], sc["value"], sc["palette"], sc["focal"], sc["detail"], accent.get("pass", "n/a"), ok, worst, a.note])
        check_stall(a.log)

    print(f"== round {a.round}: total {total}  {'PASS' if ok else 'NOT YET'}")
    for k in sc: print(f"  {k:12} {sc[k]:3} / {th[k]}  " + ("skipped (user idea: " + m.get("reason", "see tokens.json") + ")" if k in skip else ("ok" if passed[k] else "FAIL")))
    if val_fail_band: print(f"  value bands off >10 pts: ref {res['value_bands_ref']} build {res['value_bands_build']}")
    if accent["checked"]: print(f"  accent       {accent['coverage_pct']}% (allowed 0.2-{accent['max_pct']}%)  {'ok' if accent['pass'] else 'FAIL'}")
    print(f"  fix next: {worst or '-'}")
    print(f"wrote: {a.out}/ side-by-side.png squint-side-by-side.png value-diff.png score.json")
    if a.exit_code and not ok: sys.exit(2)

def check_stall(log):
    rows = list(csv.DictReader(open(log)))
    t = [int(r["total"]) for r in rows]
    if len(t) >= 4 and max(t[-3:]) - t[-4] < 2:
        print(f"[SKILL 03 match-loop] E08 stalled: last 3 rounds gained <2 points ({t[-4]} -> {t[-3:]}) -> stop, report the blocker, ask the user")
    if len(t) >= 2 and t[-1] < t[-2] - 2:
        print(f"[SKILL 03 match-loop] E09 regression: total dropped {t[-2]} -> {t[-1]} -> revert this round's change")

def strip(a):
    shots = sorted(glob.glob(os.path.join(glob.escape(a.rounds), "r*", "side-by-side.png")))
    if not shots: die("E01", f"no rounds found in {a.rounds}", "score at least one round first")
    ims = [Image.open(p) for p in shots]; w = 420; ims = [i.resize((w, round(i.height * w / i.width))) for i in ims]
    out = Image.new("RGB", (w, sum(i.height + 4 for i in ims)), "white"); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height + 4
    out.save(a.out_png); print(f"wrote {a.out_png} ({len(ims)} rounds)")

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
s = sp.add_parser("score"); s.add_argument("ref"); s.add_argument("build"); s.add_argument("out")
s.add_argument("--tokens"); s.add_argument("--ref-crop"); s.add_argument("--round", type=int, default=0)
s.add_argument("--log"); s.add_argument("--note", default="")
s.add_argument("--exit-code", action="store_true", help="exit 2 when the round does not PASS (for check scripts)")
t = sp.add_parser("strip"); t.add_argument("rounds"); t.add_argument("out_png")
a = ap.parse_args()
score(a) if a.cmd == "score" else strip(a)
