"""Map-look textures for the globe hook (lib/globe.py), like the viral Canberra Short (enno 16.12.2026): right
after the punch-in the picture snaps back out onto a MAP of the country: dark ocean and dark neighbours, the
country outlined in white, its states / regions with thin white borders, and the states filling one after another
with a warm sand colour within about 0.45 s.

    python tools/textures/make_map.py KEY ISO_A3 [--group region|name] [--bbox LON0 LON1 LAT0 LAT1] [--view DEG] [--ne DIR]

Reads Natural Earth 1:10m (public domain) ne_10m_admin_0_countries.geojson + ne_10m_admin_1_states_provinces.geojson
(+ ne_10m_lakes.geojson: big lakes stay water) from --ne (download once from github.com/nvkelso/natural-earth-vector/geojson; not in git) and the satellite patch
assets/textures/earth_<KEY>.jpg/.json (make_earth.py). Writes:
  assets/textures/map_<KEY>_fill.png   RGB = the sand fill (keeps a little of the relief), A = reveal order:
                                       0 outside the country, (k + 1) / (N + 1) for the k-th state (east first)
  assets/textures/map_<KEY>_lines.png  white lines on transparent: thick country outline, thin state borders
  assets/textures/map_<KEY>.json       bounds of both images + number of states
--group: which admin-1 field makes one coloured area (France/Spain: region, USA/Panama: name).
--bbox: limits the map to this box (e.g. Spain without the Canaries); default = the country's bounding box.
"""
import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEX = os.path.join(ROOT, "assets", "textures")
SAND = np.array([232, 172, 92], np.float32)        # Canberra fill (measured on its frames ~ #E5AA5C)


def rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def bbox_of(polys):
    xs, ys = [], []
    for poly in polys:
        for x, y in poly[0]:
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("key")
    ap.add_argument("iso")
    ap.add_argument("--group", default="name")
    ap.add_argument("--bbox", type=float, nargs=4)
    ap.add_argument("--ne", default=os.environ.get("NE_DIR", "."))
    ap.add_argument("--view", type=float, default=9.0,
                    help="view_deg of the hook: line widths are set for the frame, not for the texture")
    a = ap.parse_args()

    c0 = json.load(open(os.path.join(a.ne, "ne_10m_admin_0_countries.geojson")))
    feat = next(f for f in c0["features"] if a.iso in (f["properties"].get("ADM0_A3"), f["properties"].get("ISO_A3")))
    country = rings(feat["geometry"])
    c1 = json.load(open(os.path.join(a.ne, "ne_10m_admin_1_states_provinces.geojson")))
    states = [f for f in c1["features"] if f["properties"].get("adm0_a3") == a.iso]

    if a.bbox:
        lon0, lon1, lat0, lat1 = a.bbox
    else:
        lon0, lon1, lat0, lat1 = bbox_of(country)
    lon0, lon1, lat0, lat1 = lon0 - 0.6, lon1 + 0.6, lat0 - 0.6, lat1 + 0.6
    ppd = min(130.0, 4096.0 / (lon1 - lon0), 4096.0 / (lat1 - lat0))

    def near(poly):                                   # only polygons touching the map (no Alaska, no islands far off)
        x0, x1, y0, y1 = bbox_of([poly])
        return not (x1 < lon0 or x0 > lon1 or y1 < lat0 or y0 > lat1)
    country = [p for p in country if near(p)]
    W, H = int(round((lon1 - lon0) * ppd)), int(round((lat1 - lat0) * ppd))

    def px(pt):
        return ((pt[0] - lon0) * ppd, (lat1 - pt[1]) * ppd)

    # one id per coloured area; drawn into a label raster (no polygon library needed)
    groups = {}
    for f in states:
        g = (f["properties"].get(a.group) or f["properties"].get("name") or "?").strip() or "?"
        groups.setdefault(g, []).extend(p for p in rings(f["geometry"]) if near(p))
    keep = {}
    for g, polys in groups.items():
        if polys:
            keep[g] = polys
    order = sorted(keep, key=lambda g: -((bbox_of(keep[g])[0] + bbox_of(keep[g])[1]) / 2))   # east first
    N = len(order)
    lab = Image.new("I", (W, H), 0)
    d = ImageDraw.Draw(lab)
    for k, g in enumerate(order, 1):
        for poly in keep[g]:
            d.polygon([px(p) for p in poly[0]], fill=k)
            for hole in poly[1:]:
                d.polygon([px(p) for p in hole], fill=0)
    inside = Image.new("L", (W, H), 0)
    di = ImageDraw.Draw(inside)
    for poly in country:
        di.polygon([px(p) for p in poly[0]], fill=255)
        for hole in poly[1:]:
            di.polygon([px(p) for p in hole], fill=0)
    lk = os.path.join(a.ne, "ne_10m_lakes.geojson")   # big lakes are water, not land (Great Lakes in the states)
    if os.path.exists(lk):
        for f in json.load(open(lk))["features"]:
            for poly in rings(f["geometry"]):
                x0, x1, y0, y1 = bbox_of([poly])
                if near(poly) and max(x1 - x0, y1 - y0) > 1.5:
                    di.polygon([px(p) for p in poly[0]], fill=0)
    L = np.asarray(lab, np.int32)
    ins = np.asarray(inside) > 127
    L = np.where(ins, np.where(L > 0, L, 1 if N else 1), 0)   # gaps between admin-1 and admin-0 polygons: state 1
    if N == 0:
        N = 1

    # borders from the raster: thick where inside meets outside, thin where two areas meet
    def edges(A):
        e = np.zeros(A.shape, bool)
        e[:, 1:] |= A[:, 1:] != A[:, :-1]
        e[1:, :] |= A[1:, :] != A[:-1, :]
        return e
    coast = edges(ins.astype(np.int32))
    inner = edges(L) & ~coast & ins
    w_c = max(3, int(round(ppd * a.view * 0.005)))   # outline ~0.5 % of the frame width (France: 0.045 deg)
    w_i = max(2, int(round(ppd * a.view * 0.0019)))  # state borders ~0.2 %
    def grow(mask, w):                               # MaxFilter(1) crashes PIL, so size 1 means "as is"
        im = Image.fromarray((mask * 255).astype(np.uint8))
        k = 2 * (w // 2) + 1
        return im.filter(ImageFilter.MaxFilter(k)) if k >= 3 else im
    cimg = grow(coast, w_c)
    iimg = grow(inner, w_i)
    cl = np.asarray(cimg.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255.0
    il = np.asarray(iimg.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255.0 * 0.75
    la = np.clip(np.maximum(cl, il), 0, 1)
    lines = np.zeros((H, W, 4), np.uint8)
    lines[..., :3] = 255
    lines[..., 3] = (la * 255).astype(np.uint8)
    Image.fromarray(lines, "RGBA").save(os.path.join(TEX, f"map_{a.key}_lines.png"), optimize=True)

    # the fill: sand with a little of the satellite relief, alpha = reveal order
    eb = json.load(open(os.path.join(TEX, f"earth_{a.key}.json")))
    sat = Image.open(os.path.join(TEX, f"earth_{a.key}.jpg")).convert("RGB")
    sw, sh = sat.size
    sx0 = (lon0 - eb["lon0"]) / (eb["lon1"] - eb["lon0"]) * sw
    sx1 = (lon1 - eb["lon0"]) / (eb["lon1"] - eb["lon0"]) * sw
    sy0 = (eb["lat1"] - lat1) / (eb["lat1"] - eb["lat0"]) * sh
    sy1 = (eb["lat1"] - lat0) / (eb["lat1"] - eb["lat0"]) * sh
    s = np.asarray(sat.transform((W, H), Image.EXTENT, (sx0, sy0, sx1, sy1), Image.BICUBIC), np.float32)
    lum = s.mean(axis=2, keepdims=True) / 255.0
    rel = np.clip(lum - np.asarray(Image.fromarray((lum[..., 0] * 255).astype(np.uint8))
                                   .filter(ImageFilter.GaussianBlur(ppd * 0.6)), np.float32)[..., None] / 255.0,
                  -0.25, 0.25)
    fill = np.clip(SAND[None, None, :] * (1.0 + 0.55 * rel), 0, 255)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = fill.astype(np.uint8)
    out[..., 3] = np.where(L > 0, np.round((L + 0.0) / (N + 1) * 255), 0).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(os.path.join(TEX, f"map_{a.key}_fill.png"), optimize=True)
    json.dump({"lon0": lon0, "lon1": lon1, "lat0": lat0, "lat1": lat1, "n": N, "iso": a.iso, "areas": order},
              open(os.path.join(TEX, f"map_{a.key}.json"), "w"), ensure_ascii=False)
    print(f"map_{a.key}: {W}x{H}, {N} areas, {ppd:.0f} px/deg")


if __name__ == "__main__":
    main()
