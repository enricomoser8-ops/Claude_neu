# Vox-Papiergrund fuer Folge 43 (16:9), vorgerendert (spart Renderzeit in AE): warmes Off-White #FDFAF3 bzw. dunkles Papier,
# echte Papier-Faser-Textur (tex/paper300.jpg) multipliziert, Halftone-Overlay leicht, feines Raster mit unruhigen Linien (Roughen-Look),
# leichte Vignette. Groesse 2112x1188 (110 %), damit die Drift in AE nie Raender zeigt.
import numpy as np, os
from PIL import Image, ImageFilter, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
W, H = 2112, 1188
def tex(f, op):
    t = Image.open(os.path.join(R, 'tex', f)).convert('L').resize((W, H), Image.LANCZOS)
    a = np.asarray(t, np.float32) / 255.0
    a = (a - a.mean()) / (a.std() + 1e-6)
    return a * op
rng = np.random.default_rng(43)
def raster(step, alpha, dark):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for x in range(-step // 2, W, step):
        pts = [(x + rng.normal(0, 0.8), y) for y in range(0, H + 40, 40)]
        d.line(pts, fill=255, width=2)
    for y in range(-step // 2, H, step):
        pts = [(x, y + rng.normal(0, 0.8)) for x in range(0, W + 40, 40)]
        d.line(pts, fill=255, width=2)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    a = np.asarray(im, np.float32) / 255.0
    brk = rng.random((H // 6 + 1, W // 6 + 1)) > 0.12   # Linien mit kleinen Aussetzern (gedruckt, nicht digital)
    brk = np.kron(brk, np.ones((6, 6)))[:H, :W]
    return a * brk * alpha
def vign(strength):
    y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
    return 1 - strength * np.clip(r - 0.55, 0, 1) ** 1.6
for name, base, dark in (('papier-hell', (253, 250, 243), False), ('papier-dunkel', (27, 25, 23), True)):
    b = np.array(base, np.float32)[None, None, :] / 255.0 * np.ones((H, W, 1), np.float32)
    fib = tex('paper300.jpg', 0.035 if not dark else 0.03)
    ht = tex('halftone.jpg', 0.012 if not dark else 0.015)
    g = (fib + ht)[..., None]
    img = b * (1 + g) if not dark else b + g * 0.6
    ras = raster(128, 0.055 if not dark else 0.045, dark)[..., None]
    lc = np.array((70, 92, 120) if not dark else (190, 185, 170), np.float32) / 255.0   # Raster: kuehles Blaugrau (hell) / warmes Grau (dunkel)
    img = img * (1 - ras) + lc * ras
    img = img * vign(0.10 if not dark else 0.30)[..., None]
    img = np.clip(img * 255, 0, 255).astype(np.uint8)
    Image.fromarray(img).save(os.path.join(R, 'tex', name + '.jpg'), quality=93)
    print(name, img.reshape(-1, 3).mean(0).round(1))
