"""Earth textures for the globe hook (lib/globe.py), made in the cloud from NASA Blue Marble (public domain):
world.topo.bathy.200405.3x21600x10800.jpg (assets.science.nasa.gov, Blue Marble Next Generation, May 2004).

    python tools/textures/make_earth.py <path to world.topo.bathy...21600x10800.jpg> [--patch KEY LON0 LON1 LAT0 LAT1 ...]

Writes assets/textures/earth_base.jpg (8192 x 4096, whole world) and, per --patch, assets/textures/earth_<KEY>.jpg:
a sharp crop (60 px per degree) of the region the camera zooms into, with assets/textures/earth_<KEY>.json holding
its bounds. Both get the same look as our map shorts of 02.11. (GeoGlobeTales): ocean recoloured petrol / teal,
land slightly more saturated and brighter. The source is not in git (28 MB); the outputs ship in the PC zip.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "textures")


def recolor(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    w = np.clip((b - np.maximum(r, g) * 1.08) / 25.0, 0, 1)
    w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 255.0
    t = np.clip(b / 235.0, 0, 1) ** 1.15
    deep = np.array([14, 42, 58], np.float32)
    shallow = np.array([58, 128, 146], np.float32)
    oc = deep[None, None, :] * (1 - t[..., None]) + shallow[None, None, :] * t[..., None]
    m = a.mean(axis=2, keepdims=True)
    land = np.clip(m + (a - m) * 1.15, 0, 255) * 1.06
    o = land * (1 - w[..., None]) + oc * w[..., None]
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


def main():
    src = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    im = Image.open(src).convert("RGB")
    W, H = im.size                                    # 21600 x 10800, 60 px per degree
    ppd = W / 360.0
    base = recolor(im.resize((8192, 4096), Image.LANCZOS))
    base.save(os.path.join(OUT, "earth_base.jpg"), quality=90)
    print("earth_base.jpg", base.size)
    a = sys.argv[2:]
    while a and a[0] == "--patch":
        key, lon0, lon1, lat0, lat1 = a[1], float(a[2]), float(a[3]), float(a[4]), float(a[5])
        a = a[6:]
        box = (int(round((lon0 + 180) * ppd)), int(round((90 - lat1) * ppd)),
               int(round((lon1 + 180) * ppd)), int(round((90 - lat0) * ppd)))
        p = recolor(im.crop(box))
        p.save(os.path.join(OUT, f"earth_{key}.jpg"), quality=92)
        json.dump({"lon0": lon0, "lon1": lon1, "lat0": lat0, "lat1": lat1},
                  open(os.path.join(OUT, f"earth_{key}.json"), "w"))
        print(f"earth_{key}.jpg", p.size)


if __name__ == "__main__":
    main()
