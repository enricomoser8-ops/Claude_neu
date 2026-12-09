"""Textures of the starter kit (prefix st_): the starter hero, 8 adult and 4 kid outfits, legs, 4 face sets,
house windows, striped lawn. Used by tools/blender/lib/starter_town.py and starter_people.py (the test clip).

    python3 tools/textures/make_textures_starter.py            # everything (about 2-4 min on a small laptop)
    python3 tools/textures/make_textures_starter.py faces      # only some groups: outfits faces town

A real video gets its OWN file (make_textures_<world>.py, new prefix) written the same way: new outfits, new
faces, new signs. Copy the patterns here, never the designs.
"""
import random
import sys
import time

from toolkit import (BC, Canvas, hx, mul, mula, finish, folds, shine, soft, stitch, ribbing, buttons, text,
                     stripes_h, check_big, florals, dots, body_parts, leg, OUT)
from faces import faceset, EXPRESSIONS

P = "st_"
HERO_SKIN = "#D9A07A"


# =============================================================================== the starter hero
def hero():
    """Teal hoodie: kangaroo pocket, big round orange-and-yellow sun badge, white drawstring eyelets, ribbed hem
    and cuffs; charcoal cargo pants with side pockets and rolled cuffs."""
    base, dark = "#1FA39A", "#137A73"

    def front(c, w):
        ribbing(c, -w / 2, w / 2, -0.285, -0.37, base)
        pk = [(-0.2, -0.27), (0.2, -0.27), (0.16, -0.08), (-0.16, -0.08)]        # kangaroo pocket
        c.poly(pk, mul(base, 0.92))
        c.line(pk + [pk[0]], mul(dark, 0.95), 0.008)
        stitch(c, [(-0.185, -0.255), (-0.148, -0.095), (0.148, -0.095), (0.185, -0.255)], mul(base, 1.3))
        for sx in (-1, 1):
            c.line([(sx * 0.16, -0.08), (sx * 0.2, -0.27)], mul(dark, 0.7), 0.014)
            c.line([(sx * 0.37, 0.2), (sx * 0.17, 0.37)], mul(base, 0.82), 0.008)     # raglan seams
            c.ell(sx * 0.08, 0.27, 0.014, 0.014, hx("#E8ECF2"))                        # eyelets
        c.poly(c.arc_pts(0, 0.37, 0.15, 0.09, 180, 360), hx(dark))                      # neckline
        c.ell(0.0, 0.08, 0.105, 0.105, hx("#FF8A2A"))                                   # sun badge
        for k in range(12):
            a = k * 30
            p0 = c.arc_pts(0.0, 0.08, 0.12, 0.12, a, a, 1)[0]
            p1 = c.arc_pts(0.0, 0.08, 0.16, 0.16, a, a, 1)[0]
            c.line([p0, p1], hx("#FFD23F"), 0.014)
        c.ell(0.0, 0.08, 0.07, 0.07, hx("#FFD23F"))
        c.line(c.arc_pts(0.0, 0.065, 0.035, 0.02, 200, 340), hx("#7A3A10"), 0.008)    # its smile
        for sx in (-1, 1):
            c.ell(sx * 0.022, 0.095, 0.008, 0.01, hx("#7A3A10"))
        folds(c, [[(-0.28, 0.15), (-0.22, -0.2)], [(0.27, 0.1), (0.22, -0.18)]], col=(0, 0, 0, 40))

    def back(c, w):
        ribbing(c, -w / 2, w / 2, -0.285, -0.37, base)
        hood = c.arc_pts(0, 0.37, 0.24, 0.3, 180, 360)
        c.poly(hood, hx(dark))
        c.line(hood, mul(dark, 0.72), 0.012)
        c.line([(0, 0.37), (0, 0.1)], mul(dark, 0.78), 0.008)

    def side(c, w):
        ribbing(c, -w / 2, w / 2, -0.285, -0.37, base)
        c.line([(0, -0.3), (0, 0.37)], mul(base, 0.84), 0.008)

    def sleeve(c, w):
        ribbing(c, -w / 2, w / 2, -0.27, -0.35, base, step=0.02)
        c.line([(0.0, -0.27), (0.0, 0.37)], mul(base, 0.86), 0.006)
        c.rect(-w / 2, 0.12, w / 2, 0.06, hx("#FFD23F"))                                # yellow arm band

    body_parts(f"{P}hero", base, front, back, side, sleeve, seed=101)
    leg(f"{P}hero", "#3A3F4A", pocket=True, cuff="#4A505C", seam="#2A2E36", seed=102)


# =============================================================================== extras' outfits
ADULT = [  # name, base colour, female?
    ("polo", "#2E4A7A", False), ("flannel", "#C8322E", False), ("dress", "#F6D35A", True),
    ("stripes", "#F4F2EC", False), ("track", "#2E8A4A", False), ("cardigan", "#B39DDB", True),
    ("hawaii", "#F2783A", False), ("blouse", "#E85A8A", True),
]
SHORT_SLEEVES = ("polo", "stripes", "hawaii", "dress", "blouse")       # used with body(arm=None, short_sleeve=...)
KIDS = [("kstar", "#E84A5F"), ("kstripe", "#FFD23F"), ("kdino", "#5CB88A"), ("kdots", "#7AB8F0")]


def outfits():
    for k, (nm, col, fem) in enumerate(ADULT):
        def front(c, w, nm=nm, col=col):
            if nm == "polo":
                for sx in (-1, 1):
                    c.poly([(sx * 0.02, 0.37), (sx * 0.2, 0.37), (sx * 0.16, 0.28), (sx * 0.03, 0.3)], mul(col, 1.35))
                c.rect(-0.03, 0.36, 0.03, 0.16, mul(col, 0.8))
                buttons(c, 0.0, [0.31, 0.22], col="#F4F2EC", r=0.012)
                c.ell(0.2, 0.18, 0.03, 0.025, hx("#F2C14E"))                                  # tiny logo
            elif nm == "flannel":
                check_big(c, w, 0.74, col, "#2A1416", step=0.14)
                c.poly([(-0.12, 0.37), (0.0, 0.24), (0.12, 0.37)], hx("#F4F2EC"))            # tee under it
                buttons(c, 0.0, [0.14, 0.0, -0.14, -0.28], col="#F4F2EC", r=0.013)
                for sx in (-1, 1):
                    c.rect(sx * 0.07, 0.2, sx * 0.22, 0.06, mul(col, 0.85), r=0.01)           # chest pockets
            elif nm == "dress":
                florals(c, w, 0.74, seed=11, cols=("#F8F6F0", "#F2A23A", "#E8603A"), step=0.11)
                c.ell(0, 0.37, 0.13, 0.07, hx("#E8B48A"))
                c.rect(-0.37, -0.05, 0.37, -0.1, mul(col, 0.8))                               # waist band
            elif nm == "stripes":
                stripes_h(c, w, 0.74, "#2E5AA8", step=0.09, t=0.035, z0=0.3)
                c.poly(c.arc_pts(0, 0.37, 0.12, 0.06, 180, 360), mul(col, 0.8))
            elif nm == "track":
                c.rect(-0.02, 0.37, 0.02, -0.37, hx("#F8F6F0"))                              # zip
                for sx in (-1, 1):
                    c.rect(sx * 0.33, 0.37, sx * 0.37, -0.37, hx("#F8F6F0"))
                c.rect(-0.37, 0.37, 0.37, 0.3, mul(col, 0.8))
            elif nm == "cardigan":
                c.rect(-0.12, 0.37, 0.12, -0.37, hx("#F4F2EC"))                              # white top
                for sx in (-1, 1):
                    c.line([(sx * 0.12, 0.37), (sx * 0.12, -0.37)], mul(col, 0.75), 0.012)
                buttons(c, 0.1, [0.2, 0.06, -0.08, -0.22], col="#F4F2EC", r=0.013)
                ribbing(c, -w / 2, w / 2, -0.3, -0.37, col)
            elif nm == "hawaii":
                florals(c, w, 0.74, seed=21, cols=("#F8F6F0", "#F2D04A", "#E85A7A"), leaf="#1E7A4A", step=0.12,
                        big=0.026)
                c.poly([(-0.12, 0.37), (0.0, 0.22), (0.12, 0.37)], hx("#E8B48A"))
                buttons(c, 0.0, [0.12, -0.02, -0.16, -0.3], col="#F8F6F0", r=0.013)
            else:   # blouse with a bow
                c.poly([(-0.12, 0.37), (0.0, 0.25), (0.12, 0.37)], hx("#F2C49A"))
                c.poly([(0, 0.25), (-0.09, 0.3), (-0.09, 0.2)], hx("#F4F2EC"))
                c.poly([(0, 0.25), (0.09, 0.3), (0.09, 0.2)], hx("#F4F2EC"))
                dots(c, w, 0.74, "#F4F2EC", step=0.12, r=0.012)
            if nm not in ("cardigan", "track"):
                c.rect(-0.37, -0.33, 0.37, -0.37, mul(col, 0.85))                             # hem

        def back(c, w, nm=nm, col=col):
            if nm == "flannel":
                check_big(c, w, 0.74, col, "#2A1416", step=0.14)
            elif nm in ("dress", "hawaii"):
                florals(c, w, 0.74, seed=31 + len(nm), cols=("#F8F6F0", "#F2A23A"), step=0.11)
            elif nm == "stripes":
                stripes_h(c, w, 0.74, "#2E5AA8", step=0.09, t=0.035, z0=0.3)
            elif nm == "blouse":
                dots(c, w, 0.74, "#F4F2EC", step=0.12, r=0.012)
            c.rect(-0.37, -0.33, 0.37, -0.37, mul(col, 0.85))

        def side(c, w, nm=nm, col=col):
            back(c, w, nm, col)
            if nm == "track":
                c.rect(-0.03, 0.37, 0.03, -0.37, hx("#F8F6F0"))

        def sleeve(c, w, nm=nm, col=col):
            if nm in SHORT_SLEEVES:          # short sleeve: the image covers only the sleeve block (arms bare)
                if nm == "stripes":
                    stripes_h(c, w, 0.74, "#2E5AA8", step=0.2, t=0.08, z0=0.3)
                elif nm in ("dress", "hawaii"):
                    florals(c, w, 0.74, seed=41, cols=("#F8F6F0", "#F2A23A"), step=0.14, big=0.03)
                c.rect(-w / 2, -0.27, w / 2, -0.37, mul(col, 0.8))                                    # hem
            elif nm == "flannel":
                check_big(c, w, 0.74, col, "#2A1416", step=0.14)
                c.rect(-w / 2, -0.25, w / 2, -0.33, mul(col, 0.7))                            # rolled cuff
            elif nm == "track":
                c.rect(-0.03, 0.37, 0.0, -0.37, hx("#F8F6F0"))
                ribbing(c, -w / 2, w / 2, -0.3, -0.37, col)
            else:
                ribbing(c, -w / 2, w / 2, -0.3, -0.37, col)

        body_parts(f"{P}{nm}", col, front, back, side, sleeve, seed=200 + k * 7)
    for k, (nm, col) in enumerate(KIDS):
        def front(c, w, nm=nm, col=col):
            c.poly(c.arc_pts(0, 0.37, 0.12, 0.06, 180, 360), mul(col, 0.78))
            if nm == "kstar":
                pts = []
                for i in range(10):
                    rr = 0.13 if i % 2 == 0 else 0.055
                    a = 90 + i * 36
                    pts.append(c.arc_pts(0, 0.02, rr, rr, a, a, 1)[0])
                c.poly(pts, hx("#F8F6F0"))
            elif nm == "kstripe":
                for j, sc in enumerate(("#E84A5F", "#3F6FB5", "#5CB88A")):
                    c.rect(-0.37, 0.12 - j * 0.1, 0.37, 0.07 - j * 0.1, hx(sc))
            elif nm == "kdino":
                c.ell(0.0, -0.02, 0.14, 0.1, hx("#2E7A40"))
                c.ell(0.13, 0.1, 0.07, 0.06, hx("#2E7A40"))
                c.poly([(-0.13, -0.02), (-0.27, 0.06), (-0.12, 0.04)], hx("#2E7A40"))
                for j in range(4):
                    c.poly([(-0.08 + j * 0.05, 0.07), (-0.055 + j * 0.05, 0.13), (-0.03 + j * 0.05, 0.07)],
                           hx("#F27A3A"))
                c.ell(0.15, 0.12, 0.012, 0.012, hx("#17151C"))
            else:
                dots(c, w, 0.74, "#F8F6F0", step=0.1, r=0.016)
            c.rect(-0.37, -0.33, 0.37, -0.37, mul(col, 0.85))

        def sleeve(c, w, nm=nm, col=col):
            c.rect(-w / 2, -0.27, w / 2, -0.37, mul(col, 0.8))                                        # hem

        body_parts(f"{P}{nm}", col, front, None, None, sleeve, seed=300 + k * 7)
    leg(f"{P}jeans", "#3A5A8C", denim=True, cuff="#4A6A9C", seed=401)
    leg(f"{P}darkjeans", "#2A3550", denim=True, seed=402)
    leg(f"{P}khaki", "#C8B48A", belt="#3A2A1E", pocket=True, seed=403)
    leg(f"{P}black", "#24252B", seed=404)
    leg(f"{P}trackleg", "#2E8A4A", stripe="#F8F6F0", seed=405)
    leg(f"{P}navy", "#2A3A5C", pleats=True, seed=406)


# =============================================================================== faces
def faces():
    faceset("sthero", EXPRESSIONS, frk=True)
    faceset("stman", EXPRESSIONS)
    faceset("stwoman", EXPRESSIONS, lashes=True, lips="#C8506A", cheeks="#FF9AB0")
    faceset("stkid", EXPRESSIONS, cheeks="#FFB0A0")


# =============================================================================== town
def windows():
    """Sash windows (2 over 2): warm room behind, curtains, a lamp or a plant. Bright enough by day, and they
    glow at night (the town material uses the same image as emission)."""
    W, H = 1.2, 1.6
    walls = ["#F2D8A8", "#E8C8A0", "#F6E2B8", "#E0C4A8", "#F0D0B0", "#EAD8C0"]
    curt = ["#E8605A", "#F2ECDC", "#5AA8D8", "#F6C84A", "#9AD07A", "#E88AB8"]
    for v in range(6):
        c = BC(W, H, 480, hx(walls[v]))
        c.rect(-W / 2, -0.45, W / 2, -H / 2, mul(walls[v], 0.75))
        if v % 2 == 0:
            c.poly([(0.15, -0.2), (0.45, -0.2), (0.38, 0.05), (0.22, 0.05)], hx("#F8E8B0"))      # lamp
            c.line([(0.3, -0.2), (0.3, -0.5)], hx("#5A3A22"), 0.02)
        else:
            c.ell(-0.25, -0.28, 0.14, 0.12, hx("#3A8A4A"))                                      # plant
            c.rect(-0.33, -0.38, -0.17, -0.5, hx("#C8603A"))
        for sx in (-1, 1):
            c.poly([(sx * W / 2, H / 2), (sx * (W / 2 - 0.28), H / 2), (sx * (W / 2 - 0.12), -H / 2),
                    (sx * W / 2, -H / 2)], hx(curt[v], 240))
        c.rect(-W / 2, H / 2, W / 2, -H / 2, None, outline=hx("#FBFAF6"), width=0.08)
        c.line([(0, H / 2), (0, -H / 2)], hx("#FBFAF6"), 0.045)
        c.line([(-W / 2, 0.0), (W / 2, 0.0)], hx("#FBFAF6"), 0.07)
        soft(c, lambda L: L.line([(-0.4, 0.7), (0.2, -0.1)], hx("#FFFFFF", 70), 0.1), 0.04)
        c.save(f"{P}win{v}.png")


def lawn():
    """Lawn mowed in wide stripes (big scale, bright colours)."""
    c = BC(16.0, 8.0, 800, hx("#7EC04A"))
    for k in range(8):
        if k % 2:
            c.rect(-8.0 + k * 2.0, 4.0, -6.0 + k * 2.0, -4.0, hx("#8ED058"))
    finish(c, 4, 991, sides=False)
    c.save(f"{P}lawn.png")


GROUPS = {"outfits": [hero, outfits], "faces": [faces], "town": [windows, lawn]}


if __name__ == "__main__":
    t0 = time.time()
    names = sys.argv[1:] or list(GROUPS)
    for g in names:
        for fn in GROUPS[g]:
            fn()
            print(f"{fn.__name__} done ({time.time() - t0:.0f} s)", flush=True)
    print("textures written to", OUT)
