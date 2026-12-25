"""Draws build/world.json as a shaded map, to check the plan by eye."""
import json, sys, numpy as np
from PIL import Image, ImageDraw
from config import *
H = np.load(BUILD + "/height.npy"); W = json.load(open(BUILD + "/world.json")); dry = np.load(BUILD + "/masks.npy")[0]
def draw(x0, y0, x1, y1, px, out):
    n = px; xs = np.linspace(x0, x1, n); ys = np.linspace(y1, y0, int(n * (y1 - y0) / (x1 - x0))); s = lambda v: np.clip(((v + SIZE / 2) / SIZE * (GRID - 1)).round().astype(int), 0, GRID - 1)
    h = H[np.ix_(s(ys), s(xs))]; d = dry[np.ix_(s(ys), s(xs))][..., None]; gy, gx = np.gradient(H, 6); sh = np.clip(.75 + (gx - gy)[np.ix_(s(ys), s(xs))] * .7, .25, 1.3)[..., None]
    c = np.array([86, 104, 62.]) * (1 - d) + np.array([190, 150, 105.]) * d; c = np.where(h[..., None] > 300, [235, 238, 242.], c); c = np.where(h[..., None] < 0, np.array([40, 84, 104.]) + h[..., None] * .5, c * sh)
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); g = ImageDraw.Draw(im); k = n / (x1 - x0); P = lambda x, y: ((x - x0) * k, (y1 - y) * k)
    if abs(x0) < 1e5:
        for x in AVES: g.line([P(x, STREETS[0]), P(x, STREETS[-1])], fill=(60, 60, 60), width=max(1, int(AVE_W * k)))
        for y in STREETS: g.line([P(AVES[0], y), P(AVES[-1], y)], fill=(60, 60, 60), width=max(1, int(ST_W * k)))
    for r in W["roads"].values():
        g.line([P(*p[:2]) for p in r["pts"]], fill=(50, 50, 50), width=max(1, int(r["width"] * k)))
        for p, b in zip(r["pts"], r["bridge"]):
            if b: q = P(*p[:2]); g.ellipse([q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2], fill=(255, 60, 60))
    g.line([P(*p[:2]) for p in W["rail"]["pts"]], fill=(230, 200, 60), width=1)
    for n_, l in W["things"].items():
        col = (20, 60, 25) if n_ in ("pine", "broadleaf", "shrub", "street_tree") else (120, 60, 160) if n_ in ("sedan", "van", "taxi", "suv", "hatch", "pickup") else (255, 140, 40)
        for t in l:
            q = P(t[0], t[1]); r = .6 if n_ not in CITY else 3
            if n_ in CITY: w, dd = CITY[n_][0] * k / 2, CITY[n_][1] * k / 2; g.rectangle([q[0] - w, q[1] - dd, q[0] + w, q[1] + dd], outline=(255, 180, 90), fill=(130, 90, 70))
            else: g.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)
    im.save(out)
draw(-3072, -3072, 3072, 3072, 1400, sys.argv[1] + "/map.png"); draw(-480, -560, 480, 400, 1000, sys.argv[1] + "/city.png")
