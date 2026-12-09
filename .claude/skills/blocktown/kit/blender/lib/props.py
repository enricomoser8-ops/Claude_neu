"""Generic props, built like well-finished toys (several parts, glass, lights, rims, contact shadows):
vehicles, bikes, street furniture, garden items, trees and far scenery, house parts, furniture, playground.

Conventions: every prop returns its root empty (move / rotate / animate the root); it faces -Y when rot_z = 0
(vehicles: the front is -Y); props stand on z = 0 of their root. Seeds: random.Random(seed), never hash().
These are building blocks: each new world should still add its own landmark props (see starter_town.py).
"""
import math
import random

import bmesh
import bpy

from . import core as C
from .core import box, cone, cylinder, empty, sphere, mat, emissive, key, linear, smooth, _fcurves
from .rig import frustum, bumpy, hexcol_mul
from .tex import decal, image_mat

D = math.radians
PASTEL = ["#F7E3B5", "#BFE0F5", "#F5C6C6", "#CDE8C4", "#E8D5F5", "#F2D0A4", "#FFD9B8", "#C9E6E0", "#D8E8F0",
          "#F0E0C8"]
ROOFS = ["#5A6372", "#8A4B3A", "#3E5A7A", "#6B4E3A", "#4A6B4E", "#7A3A4A", "#3A3E48"]


# =============================================================================== helpers


def cyclic(ob):
    """Makes all the animation curves of ob loop forever (wings, swings, wheels)."""
    if ob.animation_data and ob.animation_data.action:
        for fc in _fcurves(ob.animation_data.action):
            if not any(m.type == "CYCLES" for m in fc.modifiers):
                fc.modifiers.new("CYCLES")


def tube(name, p0, p1, r, m, parent=None, coll=None, verts=10):
    """Cylinder between two points (bike frame, railings, pipes, wires). p0 != p1."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    ob = cylinder(name, r, L, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, parent, verts=verts, coll=coll)
    # point the cylinder's Z axis along (dx, dy, dz)
    from mathutils import Vector
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector((dx, dy, dz)).normalized())
    return ob


def contact_shadow(name, size, loc, parent=None, coll=None, strength=0.45):
    """Soft dark disc on the ground under an object (avoids the "floating" look). size = (x, y) diameters."""
    m = mat("#000000", rough=1.0, alpha=strength, name=f"shadow_{strength}")
    ob = cylinder(name, 0.5, 0.004, loc, m, parent, verts=24, coll=coll)
    ob.scale = (size[0], size[1], 1)
    if hasattr(ob, "visible_shadow"):
        ob.visible_shadow = False
    return ob


def root_of(name, loc, rot_z=0.0, parent=None, coll=None):
    """Root empty of a prop, at loc, turned by rot_z."""
    r = empty(name, loc, parent, coll)
    r.rotation_euler = (0, 0, rot_z)
    return r


# =============================================================================== vehicles


def wheel(name, loc, root, r=0.36, w=0.26, coll=None, rim="#D9DEE6", spokes=5):
    """Car wheel (tyre, sidewall, rim, hub, spokes), axis along X, parented to root."""
    sx = 1 if loc[0] > 0 else -1
    cylinder(f"{name}", r, w, loc, mat("#16161A", rough=0.85), root, rot=(0, D(90), 0), verts=28, coll=coll)
    cylinder(f"{name}_wall", r * 0.8, w + 0.01, loc, mat("#26262C", rough=0.7), root, rot=(0, D(90), 0), verts=28,
             coll=coll)
    cylinder(f"{name}_rim", r * 0.62, w + 0.03, loc, mat(rim, metal=0.9, rough=0.2), root, rot=(0, D(90), 0), verts=24,
             coll=coll)
    cylinder(f"{name}_hub", r * 0.18, w + 0.06, loc, mat("#9AA0A8", metal=0.9, rough=0.3), root, rot=(0, D(90), 0),
             verts=12, coll=coll)
    for k in range(spokes):
        a = k * 2 * math.pi / spokes
        box(f"{name}_sp{k}", (0.02, r * 0.95, 0.05), (loc[0] + sx * (w / 2 + 0.02), loc[1], loc[2]),
            mat("#B9BEC8", metal=0.9, rough=0.25), root, rot=(a, 0, 0), bevel=0, coll=coll)

CAR_KINDS = {
    #          length, width, body h, cabin h, cabin offset (back), cabin length ratio
    "sedan": (4.4, 1.95, 0.72, 0.62, 0.25, 0.52),
    "suv": (4.6, 2.05, 0.9, 0.78, 0.45, 0.62),
    "hatch": (3.8, 1.85, 0.72, 0.66, 0.5, 0.58),
    "pickup": (5.0, 2.05, 0.9, 0.75, -0.6, 0.34),
    "van": (4.9, 2.05, 1.0, 0.95, 0.75, 0.82),
}


def car(name, loc, rot_z, color, kind="sedan", coll=None, roof_rack=False, plate="MPL 12"):
    """Well-finished toy car: kind = sedan | suv | hatch | pickup | van (CAR_KINDS). Body with wheel arches,
    glass cabin with pillars, ringed headlights, grille bars, bumpers, mirrors, handles, plate, rimmed wheels,
    contact shadow. Front towards -Y when rot_z = 0. Parked cars: rot_z = 0 or D(180) along a north-south street.
    A camera must never start inside a parked car: check the first camera key against parked cars."""
    L, W, hb, hc, back, lc = CAR_KINDS[kind]
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    body = mat(color, rough=0.18, spec=0.8)
    dark = mat("#1A1A1E", rough=0.5)
    glass = mat("#24364F", rough=0.03, spec=1.0)
    chrome = mat("#DDE2EA", metal=0.95, rough=0.12)
    z0 = 0.32
    box(f"{name}_body", (W, L, hb), (0, 0, z0 + hb / 2), body, root, bevel=0.16, coll=coll)
    box(f"{name}_sill", (W + 0.02, L * 0.62, 0.12), (0, 0, z0 + 0.06), dark, root, bevel=0.04, coll=coll)
    for sy in (-1, 1):        # wheel arches (dark rings)
        for sx in (-1, 1):
            cylinder(f"{name}_arch{sx}{sy}", 0.46, 0.06, (sx * (W / 2 - 0.02), sy * L * 0.31, 0.38), dark, root,
                     rot=(0, D(90), 0), verts=24, coll=coll)
    cy = back
    cab_l = L * lc
    if kind == "pickup":
        box(f"{name}_bed", (W - 0.1, L * 0.42, 0.06), (0, L * 0.28, z0 + hb + 0.0), dark, root, bevel=0.02, coll=coll)
        for sx in (-1, 1):
            box(f"{name}_bedside{sx}", (0.08, L * 0.42, 0.3), (sx * (W / 2 - 0.05), L * 0.28, z0 + hb + 0.14), body,
                root, bevel=0.03, coll=coll)
        box(f"{name}_tailgate", (W - 0.1, 0.08, 0.3), (0, L / 2 - 0.05, z0 + hb + 0.14), body, root, bevel=0.03,
            coll=coll)
    box(f"{name}_cabin", (W * 0.88, cab_l, hc), (0, cy, z0 + hb + hc / 2 - 0.02), glass, root, bevel=0.14, coll=coll)
    box(f"{name}_roof", (W * 0.86, cab_l * 0.86, 0.09), (0, cy + 0.02, z0 + hb + hc - 0.03), body, root, bevel=0.05,
        coll=coll)
    for sx in (-1, 1):        # pillars (windscreen, middle, back)
        for k, fy in enumerate((-0.47, 0.0, 0.47)):
            box(f"{name}_pillar{sx}{k}", (0.07, 0.1, hc * 0.9), (sx * W * 0.44, cy + fy * cab_l, z0 + hb + hc * 0.45),
                body, root, bevel=0.02, coll=coll)
    if roof_rack:
        for sx in (-1, 1):
            box(f"{name}_rack{sx}", (0.05, cab_l * 0.8, 0.06), (sx * W * 0.35, cy, z0 + hb + hc + 0.05), dark, root,
                bevel=0.01, coll=coll)
    # front
    fy = -L / 2
    box(f"{name}_grille", (W * 0.48, 0.06, 0.24), (0, fy - 0.01, z0 + hb * 0.5), dark, root, bevel=0.03, coll=coll)
    for k in range(3):
        box(f"{name}_grillebar{k}", (W * 0.46, 0.07, 0.025), (0, fy - 0.015, z0 + hb * 0.5 - 0.07 + k * 0.07), chrome,
            root, bevel=0, coll=coll)
    for sx in (-1, 1):
        cylinder(f"{name}_hlring{sx}", 0.14, 0.06, (sx * W * 0.34, fy - 0.01, z0 + hb * 0.62), chrome, root,
                 rot=(D(90), 0, 0), verts=20, coll=coll)
        cylinder(f"{name}_hl{sx}", 0.11, 0.07, (sx * W * 0.34, fy - 0.02, z0 + hb * 0.62), emissive("#FFF8E6", 2.5),
                 root, rot=(D(90), 0, 0), verts=20, coll=coll)
        box(f"{name}_ind{sx}", (0.16, 0.05, 0.06), (sx * W * 0.4, fy - 0.01, z0 + hb * 0.4),
            mat("#FFA640", emit="#FFA640", emit_strength=0.5), root, bevel=0.01, coll=coll)
        box(f"{name}_tl{sx}", (0.32, 0.06, 0.16), (sx * W * 0.36, L / 2 + 0.01, z0 + hb * 0.66),
            mat("#D6283B", emit="#FF2A2A", emit_strength=1.2), root, bevel=0.03, coll=coll)
        box(f"{name}_mirror{sx}", (0.2, 0.1, 0.13), (sx * (W / 2 + 0.1), cy - cab_l * 0.45, z0 + hb + 0.1), body, root,
            bevel=0.03, coll=coll)
        box(f"{name}_mirrorg{sx}", (0.15, 0.02, 0.09), (sx * (W / 2 + 0.1), cy - cab_l * 0.45 + 0.06, z0 + hb + 0.1),
            chrome, root, bevel=0, coll=coll)
        for k, yy in enumerate((cy - cab_l * 0.22, cy + cab_l * 0.24)):
            box(f"{name}_handle{sx}{k}", (0.03, 0.16, 0.04), (sx * (W / 2 + 0.005), yy, z0 + hb * 0.82), chrome, root,
                bevel=0, coll=coll)
            box(f"{name}_doorline{sx}{k}", (0.01, 0.015, hb * 0.8), (sx * (W / 2 + 0.002), yy + cab_l * 0.24,
                                                                      z0 + hb * 0.55), dark, root, bevel=0, coll=coll)
        for sy in (-1, 1):
            wheel(f"{name}_wheel{sx}{sy}", (sx * (W / 2 - 0.13), sy * L * 0.31, 0.36), root, coll=coll)
    for sy, nm in ((-1, "front"), (1, "rear")):
        box(f"{name}_bumper_{nm}", (W * 1.03, 0.24, 0.24), (0, sy * (L / 2 + 0.03), z0 + 0.12), mat("#2B2D33", rough=0.4),
            root, bevel=0.08, coll=coll)
        box(f"{name}_bumperc_{nm}", (W * 0.9, 0.04, 0.04), (0, sy * (L / 2 + 0.15), z0 + 0.18), chrome, root, bevel=0,
            coll=coll)
    box(f"{name}_plate", (0.52, 0.03, 0.15), (0, L / 2 + 0.16, z0 + 0.3), mat("#F4F1EA"), root, bevel=0.01, coll=coll)
    box(f"{name}_platetxt", (0.4, 0.035, 0.05), (0, L / 2 + 0.165, z0 + 0.3), mat("#1F2F52"), root, bevel=0, coll=coll)
    contact_shadow(f"{name}_shadow", (W * 1.25, L * 1.1), (0, 0, 0.012), root, coll)
    return root


def school_bus(name, loc, rot_z, coll=None):
    """Yellow school bus: hood, grille, headlights, tail lights, black bumpers and stripes, 7 windows per side,
    folding door, STOP sign, SCHOOL BUS lettering (3D text), rimmed wheels. Front towards -Y."""
    r = root_of(name, loc, rot_z, coll=coll)
    y = mat("#F2B530", rough=0.35, spec=0.6)
    blk = mat("#1E1E24", rough=0.5)
    glass = mat("#2B3A55", rough=0.05, spec=0.9)
    box(f"{name}_body", (2.5, 9.0, 2.5), (0, 0.5, 1.75), y, r, bevel=0.18, coll=coll)
    box(f"{name}_hood", (2.3, 1.7, 1.3), (0, -4.6, 1.15), y, r, bevel=0.2, coll=coll)
    box(f"{name}_grille", (1.2, 0.05, 0.6), (0, -5.46, 1.1), blk, r, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        cylinder(f"{name}_head{sx}", 0.14, 0.06, (sx * 0.85, -5.47, 1.2), mat("#FFF6D0", emit="#FFF6D0", emit_strength=2.0),
                 r, rot=(D(90), 0, 0), verts=14, coll=coll)
        box(f"{name}_tail{sx}", (0.2, 0.05, 0.3), (sx * 1.0, 5.02, 1.4), mat("#D7263D", emit="#D7263D", emit_strength=1.0),
            r, bevel=0.02, coll=coll)
    for k, yy in enumerate((-5.5, 5.05)):
        box(f"{name}_bumper{k}", (2.6, 0.2, 0.25), (0, yy, 0.6), blk, r, bevel=0.04, coll=coll)
    for z in (1.15, 2.05):
        for sx in (-1, 1):
            box(f"{name}_stripe{sx}{z}", (0.02, 9.0, 0.08), (sx * 1.26, 0.5, z), blk, r, bevel=0, coll=coll)
    for k in range(7):
        for sx in (-1, 1):
            box(f"{name}_win{k}{sx}", (0.04, 0.95, 0.75), (sx * 1.26, -2.6 + k * 1.15, 2.4), glass, r, bevel=0.03,
                coll=coll)
    box(f"{name}_wind", (2.2, 0.04, 0.85), (0, -4.02, 2.3), glass, r, bevel=0.03, coll=coll)
    box(f"{name}_door", (0.04, 0.9, 1.8), (-1.27, -3.2, 1.5), glass, r, bevel=0.02, coll=coll)
    sp = cylinder(f"{name}_stop", 0.22, 0.03, (-1.32, -2.6, 2.0), mat("#D7263D"), r, rot=(0, D(90), 0), verts=8,
                  coll=coll)
    C.text(f"{name}_txt", "SCHOOL BUS", 0.24, (0, -4.07, 2.86), blk, r, extrude=0.01, coll=coll)
    for sx in (-1, 1):                     # side lettering, readable from outside (normal = +-X)
        C.text(f"{name}_side{sx}", "SCHOOL BUS", 0.3, (sx * 1.27, 0.5, 2.88), blk, r, rot=(D(90), 0, D(90 * sx)),
               extrude=0.01, coll=coll)
    for yy in (-3.6, 3.2):
        for sx in (-1, 1):
            cylinder(f"{name}_wh{sx}{yy}", 0.55, 0.4, (sx * 1.15, yy, 0.55), mat("#1A1A1E", rough=0.7), r,
                     rot=(0, D(90), 0), coll=coll)
            cylinder(f"{name}_rim{sx}{yy}", 0.3, 0.42, (sx * 1.15, yy, 0.55), mat("#C8CCD4", metal=0.8), r,
                     rot=(0, D(90), 0), verts=16, coll=coll)
    return r


def bike(name, loc, rot_z, color="#3FA9F5", coll=None, bow=True):
    """Kid's bike: tube frame, thin-spoked wheels, tyres, mudguards, handlebar with grips, ribbons and bell,
    saddle, crank + chain, front basket, kickstand; bow=True adds a big red gift bow. Front towards -Y."""
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    fr = mat(color, rough=0.2, spec=0.8)
    steel = mat("#DADDE3", metal=0.9, rough=0.2)
    tire = mat("#18181C", rough=0.85)
    R, Z = 0.34, 0.36
    for nm, sy in (("f", -0.56), ("r", 0.52)):
        # tyre = ring of 24 small rounded blocks
        for k in range(24):
            a = k * 2 * math.pi / 24
            box(f"{name}_tire{nm}{k}", (0.07, 0.1, 0.08), (0, sy + math.cos(a) * R, Z + math.sin(a) * R), tire, root,
                rot=(-a, 0, 0), bevel=0.02, coll=coll)
        for k in range(24):
            a = k * 2 * math.pi / 24
            box(f"{name}_rim{nm}{k}", (0.04, 0.09, 0.03), (0, sy + math.cos(a) * (R - 0.06), Z + math.sin(a) * (R - 0.06)),
                steel, root, rot=(-a, 0, 0), bevel=0, coll=coll)
        for k in range(8):
            box(f"{name}_spoke{nm}{k}", (0.008, 0.012, (R - 0.06) * 2), (0, sy, Z), steel, root, rot=(D(22.5 * k), 0, 0),
                bevel=0, coll=coll)
        cylinder(f"{name}_hub{nm}", 0.045, 0.12, (0, sy, Z), steel, root, rot=(0, D(90), 0), verts=12, coll=coll)
        for k in range(7):     # mudguard (arc)
            a = D(20 + k * 22)
            box(f"{name}_fender{nm}{k}", (0.11, 0.1, 0.02), (0, sy + math.cos(a) * (R + 0.06), Z + math.sin(a) * (R + 0.06)),
                fr, root, rot=(-a + D(90), 0, 0), bevel=0, coll=coll)
    # frame (local points: y towards the back)
    P = dict(head=(0, -0.42, 0.78), head_lo=(0, -0.38, 0.6), seat=(0, 0.16, 0.8), bb=(0, 0.02, 0.32),
             rear=(0, 0.52, Z), front=(0, -0.56, Z))
    for a_, b_ in (("head", "seat"), ("head_lo", "bb"), ("seat", "bb"), ("seat", "rear"), ("bb", "rear")):
        tube(f"{name}_t_{a_}_{b_}", P[a_], P[b_], 0.032, fr, root, coll)
    tube(f"{name}_fork", P["head"], P["front"], 0.028, fr, root, coll)
    tube(f"{name}_stem", P["head"], (0, -0.44, 0.92), 0.026, steel, root, coll)
    box(f"{name}_bar", (0.62, 0.04, 0.04), (0, -0.44, 0.93), steel, root, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_grip{sx}", (0.13, 0.055, 0.055), (sx * 0.28, -0.44, 0.93), mat("#E84A5F", rough=0.6), root,
            bevel=0.02, coll=coll)
        for k in range(3):     # ribbons on the grips
            box(f"{name}_ribbon{sx}{k}", (0.012, 0.012, 0.2), (sx * (0.33 + k * 0.012), -0.44, 0.83),
                mat(["#FFD23F", "#FFFFFF", "#3FA9F5"][k]), root, rot=(D(8 * k), 0, 0), bevel=0, coll=coll)
    cylinder(f"{name}_bell", 0.035, 0.03, (-0.18, -0.44, 0.97), mat("#FFD23F", metal=0.7, rough=0.2), root, verts=12,
             coll=coll)
    tube(f"{name}_seatpost", P["seat"], (0, 0.18, 0.88), 0.022, steel, root, coll)
    box(f"{name}_seat", (0.15, 0.3, 0.07), (0, 0.18, 0.9), mat("#222226", rough=0.5), root, bevel=0.03, coll=coll)
    cylinder(f"{name}_chainring", 0.1, 0.03, (0.06, 0.02, 0.32), steel, root, rot=(0, D(90), 0), verts=20, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_crank{sx}", (0.03, 0.03, 0.18), (sx * 0.08, 0.02, 0.32), steel, root, rot=(D(40 * sx), 0, 0),
            bevel=0, coll=coll)
        box(f"{name}_pedal{sx}", (0.1, 0.07, 0.03), (sx * 0.12, 0.02 + sx * 0.06, 0.32 - sx * 0.07), mat("#2B2B30"),
            root, bevel=0.01, coll=coll)
    tube(f"{name}_chain", (0.06, 0.02, 0.32), (0.06, 0.52, Z), 0.012, mat("#55555E", metal=0.6), root, coll)
    box(f"{name}_basket", (0.36, 0.28, 0.22), (0, -0.62, 0.86), mat("#F2E3C8", rough=0.8, pattern="tiles", pscale=0.05),
        root, bevel=0.03, coll=coll)
    tube(f"{name}_kick", (0.05, 0.3, 0.33), (0.18, 0.36, 0.0), 0.015, steel, root, coll)
    if bow:
        bm = mat("#E84A5F", rough=0.35, spec=0.6)
        piv = empty(f"{name}_bow", (0, -0.62, 1.04), root, coll)
        for sx in (-1, 1):
            sp = sphere(f"{name}_bowloop{sx}", 0.12, (sx * 0.13, 0, 0.02), bm, piv, segs=14, coll=coll)
            sp.scale = (1.3, 0.55, 0.8)
            box(f"{name}_bowtail{sx}", (0.06, 0.03, 0.28), (sx * 0.07, 0.0, -0.18), bm, piv, rot=(0, D(18 * sx), 0),
                bevel=0.01, coll=coll)
        sphere(f"{name}_bowknot", 0.06, (0, 0, 0.0), bm, piv, segs=12, coll=coll)
    contact_shadow(f"{name}_shadow", (0.5, 1.6), (0, 0, 0.012), root, coll, strength=0.35)
    return root


def skateboard(name, loc=(0, 0, 0), rot_z=0.0, coll=None, color="#FF7A1A", parent=None):
    """Skateboard with kicked-up ends, black grip, trucks, 4 white wheels. Front towards -Y."""
    root = empty(name, loc, parent, coll)
    root.rotation_euler = (0, 0, rot_z)
    deck = mat(color, rough=0.4)
    box(f"{name}_deck", (0.24, 0.62, 0.03), (0, 0, 0.11), deck, root, bevel=0.012, coll=coll)
    box(f"{name}_grip", (0.23, 0.6, 0.006), (0, 0, 0.127), mat("#1A1A1E", rough=0.95), root, bevel=0, coll=coll)
    for sy in (-1, 1):
        box(f"{name}_kick{sy}", (0.24, 0.16, 0.03), (0, sy * 0.37, 0.14), deck, root, rot=(D(-22 * sy), 0, 0),
            bevel=0.012, coll=coll)
        box(f"{name}_truck{sy}", (0.2, 0.05, 0.05), (0, sy * 0.21, 0.075), mat("#C8CCD4", metal=0.8, rough=0.3), root,
            bevel=0.01, coll=coll)
        for sx in (-1, 1):
            cylinder(f"{name}_w{sy}{sx}", 0.032, 0.035, (sx * 0.11, sy * 0.21, 0.034), mat("#F4F1EA", rough=0.4), root,
                     rot=(0, D(90), 0), verts=12, coll=coll)
    return root


def kick_scooter(name, coll=None, color="#3FA9F5"):
    """Kick scooter (deck, stem, handlebar, wheels) at the origin: place it with hold() or move its root."""
    root = empty(name, (0, 0, 0), coll=coll)
    m = mat(color, rough=0.25, spec=0.7)
    steel = mat("#C8CCD4", metal=0.8, rough=0.25)
    box(f"{name}_deck", (0.16, 0.7, 0.05), (0, 0.02, 0.1), m, root, bevel=0.02, coll=coll)
    box(f"{name}_grip", (0.15, 0.6, 0.006), (0, 0.03, 0.128), mat("#1A1A1E", rough=0.95), root, bevel=0, coll=coll)
    tube(f"{name}_stem", (0, -0.36, 0.12), (0, -0.4, 0.95), 0.025, steel, root, coll)
    box(f"{name}_bar", (0.5, 0.04, 0.04), (0, -0.4, 0.96), steel, root, bevel=0.01, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_grip{sx}", (0.1, 0.05, 0.05), (sx * 0.22, -0.4, 0.96), mat("#1A1A1E"), root, bevel=0.02,
            coll=coll)
    for sy in (-0.38, 0.38):
        cylinder(f"{name}_w{sy}", 0.075, 0.045, (0, sy, 0.075), mat("#7FD0FF", rough=0.3), root, rot=(0, D(90), 0),
                 verts=14, coll=coll)
        cylinder(f"{name}_wh{sy}", 0.03, 0.05, (0, sy, 0.075), steel, root, rot=(0, D(90), 0), verts=10, coll=coll)
    box(f"{name}_brake", (0.12, 0.14, 0.03), (0, 0.4, 0.15), m, root, bevel=0.01, coll=coll)
    return root


# =============================================================================== street


def lamp_post(name, loc, coll=None, rot_z=0.0):
    """Classic street lantern on an iron post, with a hanging flower basket on an arm (+X side). Add a
    kit.night_light() near the lantern if the story has a night mood."""
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    iron = mat("#2B3340", rough=0.4, metal=0.5)
    cylinder(f"{name}_base", 0.22, 0.5, (0, 0, 0.25), iron, root, verts=12, coll=coll)
    cylinder(f"{name}_pole", 0.07, 4.2, (0, 0, 2.5), iron, root, verts=10, coll=coll)
    cylinder(f"{name}_ring", 0.12, 0.1, (0, 0, 1.2), iron, root, verts=12, coll=coll)
    frustum(f"{name}_cap", 0.22, 0.05, 0.25, (0, 0, 4.98), iron, root, verts=8, coll=coll)
    box(f"{name}_lantern", (0.32, 0.32, 0.42), (0, 0, 4.7), mat("#FFF1D0", emit="#FFD9A0", emit_strength=0.4, rough=0.3),
        root, bevel=0.03, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_frame{sx}{sy}", (0.04, 0.04, 0.44), (sx * 0.16, sy * 0.16, 4.7), iron, root, bevel=0,
                coll=coll)
    # hanging flower basket
    box(f"{name}_arm", (0.9, 0.05, 0.05), (0.45, 0, 4.1), iron, root, bevel=0, coll=coll)
    frustum(f"{name}_basket", 0.12, 0.22, 0.2, (0.85, 0, 3.75), mat("#5A3A22", rough=0.8), root, verts=12, coll=coll)
    r = random.Random(len(name))
    for k in range(7):
        a = k * 2 * math.pi / 7
        sphere(f"{name}_fl{k}", 0.09, (0.85 + math.cos(a) * 0.15, math.sin(a) * 0.15, 3.85),
               mat(r.choice(["#FF5E8A", "#FFD24D", "#B04DFF", "#FFFFFF"]), rough=0.6), root, segs=8, coll=coll)
    sphere(f"{name}_green", 0.2, (0.85, 0, 3.78), mat("#3E9A3A", rough=0.8), root, segs=10, coll=coll).scale = (1, 1, 0.6)
    return root


def power_pole(name, loc, coll=None):
    """Wooden utility pole with a cross bar, insulators and a transformer (link them with wires())."""
    root = empty(name, loc, coll=coll)
    wood = mat("#6E4A2C", rough=0.85, noise=0.15)
    cylinder(f"{name}_pole", 0.13, 8.5, (0, 0, 4.25), wood, root, verts=10, coll=coll)
    box(f"{name}_bar", (0.12, 1.8, 0.12), (0, 0, 7.8), wood, root, bevel=0.02, coll=coll)
    for sy in (-0.75, 0.0, 0.75):
        cylinder(f"{name}_ins{sy}", 0.05, 0.14, (0, sy, 7.93), mat("#3E7C9A", rough=0.2, spec=0.8), root, verts=10,
                 coll=coll)
    cylinder(f"{name}_tf", 0.22, 0.6, (0.3, 0, 6.6), mat("#8A9098", metal=0.6, rough=0.4), root, verts=14, coll=coll)
    return root


def wires(name, a, b, coll=None, sag=0.6, n=8):
    """Sagging cable between two points a and b (thin segments)."""
    m = mat("#1A1A1E", rough=0.6)
    pts = []
    for k in range(n + 1):
        t = k / n
        pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                    a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)))
    for k in range(n):
        tube(f"{name}_{k}", pts[k], pts[k + 1], 0.012, m, None, coll, verts=5)


def string_lights(name, a, b, n, coll, sag=0.35, cols=("#FFE28A", "#FF9AC8", "#8AD8FF", "#B8F28A")):
    """Party string lights: n glowing bulbs along a sagging wire from a to b."""
    wires(f"{name}_w", a, b, coll, sag=sag, n=8)
    for k in range(n):
        t = (k + 0.5) / n
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t))
        c_ = cols[k % len(cols)]
        sphere(f"{name}{k}", 0.06, p, mat(c_, rough=0.3, emit=c_, emit_strength=2.2), None, segs=8, coll=coll)


def bunting(name, a, b, coll=None, sag=0.8, n=18, seed=1):
    """Bunting: coloured triangular flags along a cord between two points."""
    r = random.Random(seed)
    wires(f"{name}_cord", a, b, coll, sag=sag, n=8)
    cols = ["#E84A5F", "#FFD23F", "#3FA9F5", "#5CC98A", "#B07CF0", "#FF8A3D"]
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for k in range(1, n):
        t = k / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        z = a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)
        f = cone(f"{name}_flag{k}", 0.2, 0.36, (x, y, z - 0.19), mat(cols[k % len(cols)], rough=0.6), None, verts=3,
                 coll=coll, rot=(D(180), 0, ang))
        f.scale = (1.0, 0.15, 1.0)


def hydrant(name, loc, coll=None):
    """Red fire hydrant."""
    root = empty(name, loc, coll=coll)
    red = mat("#D7263D", rough=0.35)
    cylinder(f"{name}_body", 0.13, 0.55, (0, 0, 0.3), red, root, verts=14, coll=coll)
    sphere(f"{name}_top", 0.14, (0, 0, 0.6), red, root, segs=12, coll=coll).scale = (1, 1, 0.7)
    cylinder(f"{name}_cap", 0.04, 0.06, (0, 0, 0.72), mat("#F2C14E", metal=0.6), root, verts=10, coll=coll)
    for a in (0, 90, 180):
        cylinder(f"{name}_out{a}", 0.055, 0.12, (math.cos(D(a)) * 0.15, math.sin(D(a)) * 0.15, 0.42), red, root,
                 rot=(0, D(90), D(a)), verts=10, coll=coll)
    cylinder(f"{name}_base", 0.17, 0.06, (0, 0, 0.03), red, root, verts=14, coll=coll)
    return root


def mailbox(name, loc, rot_z, coll=None, color="#D7263D", number=None):
    """American curbside mailbox: post, rounded box, door on a hinge (pivot "<name>_lidpivot", negative X
    rotation opens it), yellow flag ("<name>_flag"), house number in 3D text on both sides, flowers at the foot.
    Returns a dict: root, body, lid, flag."""
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    post = mat("#F4F1EA", rough=0.6)
    box(f"{name}_post", (0.14, 0.14, 1.0), (0, 0, 0.5), post, root, bevel=0.02, coll=coll)
    box(f"{name}_arm", (0.1, 0.5, 0.08), (0, 0.0, 0.98), post, root, bevel=0.02, coll=coll)
    body = empty(f"{name}_bodypivot", (0, 0, 1.0), root, coll)
    bm = mat(color, rough=0.25, spec=0.7)
    box(f"{name}_box", (0.42, 0.75, 0.26), (0, 0, 0.13), bm, body, bevel=0.04, coll=coll)
    cylinder(f"{name}_dome", 0.21, 0.75, (0, 0, 0.26), bm, body, rot=(D(90), 0, 0), verts=24, coll=coll).scale = (1, 0.62, 1)
    flag = box(f"{name}_flag", (0.03, 0.22, 0.08), (0.23, 0.15, 0.36), mat("#FFD24A"), body, bevel=0, coll=coll)
    box(f"{name}_flagpole", (0.03, 0.03, 0.3), (0.23, 0.25, 0.2), mat("#FFD24A"), body, bevel=0, coll=coll)
    lid = empty(f"{name}_lidpivot", (0, -0.38, 0.01), body, coll)
    box(f"{name}_lid", (0.42, 0.04, 0.3), (0, 0, 0.15), bm, lid, bevel=0.02, coll=coll)
    cylinder(f"{name}_lidtop", 0.21, 0.04, (0, 0, 0.29), bm, lid, rot=(D(90), 0, 0), verts=24, coll=coll).scale = (1, 0.62, 1)
    box(f"{name}_lidhandle", (0.08, 0.04, 0.03), (0, -0.03, 0.22), mat("#DDE2EA", metal=0.8), lid, bevel=0, coll=coll)
    if number:
        for sx in (-1, 1):
            C.text(f"{name}_num{sx}", str(number), 0.13, (sx * 0.222, 0.05, 0.12), mat("#FFFFFF"), body,
                   rot=(D(90), 0, D(90 * sx)), extrude=0.004, coll=coll)        # normal = +-X: never mirrored
    for k in range(5):     # flowers at the foot
        a = k * 2 * math.pi / 5
        sphere(f"{name}_ftfl{k}", 0.07, (math.cos(a) * 0.22, math.sin(a) * 0.22, 0.12),
               mat(["#FF5E8A", "#FFD24D", "#FFFFFF", "#B04DFF", "#FF8A3D"][k]), root, segs=8, coll=coll)
    sphere(f"{name}_ftleaf", 0.28, (0, 0, 0.06), mat("#3E9A3A", rough=0.85), root, segs=12, coll=coll).scale = (1, 1, 0.35)
    return {"root": root, "body": body, "lid": lid, "flag": flag}


def bench(name, loc, rot_z=0.0, coll=None):
    """Park bench: wooden slats and backrest on iron legs (sit at seat_h = 0.5)."""
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    wood = mat("#B07A46", rough=0.6, pattern="planks", pscale=0.4)
    iron = mat("#2B3340", rough=0.4, metal=0.5)
    for k in range(3):
        box(f"{name}_slat{k}", (1.8, 0.12, 0.05), (0, -0.15 + k * 0.14, 0.48), wood, root, bevel=0.01, coll=coll)
    for k in range(2):
        box(f"{name}_back{k}", (1.8, 0.05, 0.12), (0, 0.2, 0.72 + k * 0.16), wood, root, rot=(D(-10), 0, 0), bevel=0.01,
            coll=coll)
    for sx in (-1, 1):
        box(f"{name}_leg{sx}", (0.06, 0.45, 0.48), (sx * 0.8, 0, 0.24), iron, root, bevel=0.01, coll=coll)
        box(f"{name}_arm{sx}", (0.06, 0.45, 0.4), (sx * 0.85, 0.05, 0.7), iron, root, bevel=0.01, coll=coll)
    return root


def fence(name, p0, p1, parent, coll, h=1.0, gap=0.32):
    """White picket fence from p0 to p1, built as ONE mesh (fast even with hundreds of pickets)."""
    import math as _m
    x0, y0, _ = p0
    x1, y1, _ = p1
    L = _m.hypot(x1 - x0, y1 - y0)
    if L < 0.5:
        return None
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bm = bmesh.new()
    n = int(L / gap) + 1
    for k in range(n):
        cx, cy = x0 + ux * k * gap, y0 + uy * k * gap
        res = bmesh.ops.create_cube(bm, size=1.0)
        for v in res["verts"]:
            v.co.x = cx + v.co.x * 0.12
            v.co.y = cy + v.co.y * 0.05
            v.co.z = (v.co.z + 0.5) * h
        tip = bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.085, radius2=0.0, depth=0.16)
        for v in tip["verts"]:
            v.co.y *= 0.4
            v.co.x += cx
            v.co.y += cy
            v.co.z += h + 0.08
    for zz in (0.3, 0.75):
        res = bmesh.ops.create_cube(bm, size=1.0)
        for v in res["verts"]:
            t = v.co.x + 0.5
            v.co.x, v.co.y, v.co.z = x0 + ux * L * t, y0 + uy * L * t - 0.04 + v.co.y * 0.04, zz + v.co.z * 0.08
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    ob.parent = parent
    me.materials.append(mat("#FFFFFF", rough=0.45))
    return ob


def bike_rack(name, loc, rot_z=0.0, coll=None, n=4, seed=0):
    """Bike rack with n-1 parked bikes."""
    rr = random.Random(seed)
    r = root_of(name, loc, rot_z, coll=coll)
    for k in range(n + 1):
        tube(f"{name}_loop{k}", (-1.2 + k * 0.6, 0, 0), (-1.2 + k * 0.6, 0, 0.8), 0.03, mat("#C8CCD4", metal=0.8), r,
                coll)
    tube(f"{name}_top", (-1.2, 0, 0.8), (-1.2 + n * 0.6, 0, 0.8), 0.03, mat("#C8CCD4", metal=0.8), r, coll)
    for k in range(n - 1):
        bike(f"{name}_bike{k}", (-0.9 + k * 0.6, -0.4, 0.0), D(90), rr.choice(BAGS), coll=coll, bow=False).parent = r
    return r


# =============================================================================== gardens and yards


def gnome(name, loc, rot_z=0.0, coll=None, hat="#D7263D"):
    """Garden gnome."""
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    frustum(f"{name}_body", 0.13, 0.1, 0.22, (0, 0, 0.11), mat("#3F6FB5", rough=0.5), root, verts=12, coll=coll)
    sphere(f"{name}_head", 0.08, (0, 0, 0.28), mat("#F7CFAE"), root, segs=12, coll=coll)
    sphere(f"{name}_beard", 0.08, (0, -0.04, 0.24), mat("#FFFFFF", rough=0.8), root, segs=12, coll=coll).scale = (1, 0.8, 1.1)
    cone(f"{name}_hat", 0.09, 0.22, (0, 0, 0.42), mat(hat, rough=0.4), root, verts=12, coll=coll)
    sphere(f"{name}_nose", 0.025, (0, -0.08, 0.28), mat("#FF9A8A"), root, segs=8, coll=coll)
    return root


def flower_bed(name, loc, size, coll=None, seed=0, cols=None):
    """Flower bed of size (w, d): wooden edging + soil + flowers (stems, leaves, coloured heads)."""
    r = random.Random(seed)
    cols = cols or ["#FF5E8A", "#FFD24D", "#FF8A3D", "#B04DFF", "#FFFFFF", "#FF3D5A"]
    root = empty(name, loc, coll=coll)
    w, d = size
    box(f"{name}_soil", (w, d, 0.1), (0, 0, 0.05), mat("#5A3A22", rough=0.95, noise=0.2), root, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_edgex{sx}", (0.06, d + 0.06, 0.16), (sx * w / 2, 0, 0.08), mat("#A97A4A", rough=0.7), root,
            bevel=0.01, coll=coll)
        box(f"{name}_edgey{sx}", (w + 0.06, 0.06, 0.16), (0, sx * d / 2, 0.08), mat("#A97A4A", rough=0.7), root,
            bevel=0.01, coll=coll)
    leaf = mat("#3E9A3A", rough=0.8)
    n = int(w * d / 0.07)
    for k in range(min(n, 60)):
        x, y = r.uniform(-w / 2 + 0.08, w / 2 - 0.08), r.uniform(-d / 2 + 0.08, d / 2 - 0.08)
        h = r.uniform(0.18, 0.38)
        box(f"{name}_stem{k}", (0.02, 0.02, h), (x, y, 0.1 + h / 2), leaf, root, bevel=0, coll=coll)
        sphere(f"{name}_leaf{k}", 0.06, (x, y, 0.14), leaf, root, segs=8, coll=coll).scale = (1.2, 1.2, 0.5)
        sphere(f"{name}_fl{k}", r.uniform(0.045, 0.07), (x, y, 0.1 + h), mat(r.choice(cols), rough=0.5), root, segs=8,
               coll=coll)
    return root


def bird_bath(name, loc, coll=None):
    """Stone bird bath with water."""
    root = empty(name, loc, coll=coll)
    stone = mat("#C9C4BA", rough=0.8, noise=0.15)
    frustum(f"{name}_foot", 0.2, 0.08, 0.6, (0, 0, 0.3), stone, root, verts=12, coll=coll)
    frustum(f"{name}_bowl", 0.12, 0.38, 0.14, (0, 0, 0.66), stone, root, verts=20, coll=coll)
    cylinder(f"{name}_water", 0.33, 0.02, (0, 0, 0.72), mat("#7FC8F0", rough=0.05, spec=1.0), root, verts=20, coll=coll)
    return root


def swing_set(name, loc, rot_z=0.0, coll=None):
    """Swing set with two swings that sway in a loop."""
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    m = mat("#E84A5F", rough=0.4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(f"{name}_leg{sx}{sy}", (sx * 1.4, sy * 0.7, 0), (sx * 1.3, 0, 2.2), 0.05, m, root, coll)
    tube(f"{name}_top", (-1.4, 0, 2.2), (1.4, 0, 2.2), 0.06, mat("#3FA9F5", rough=0.4), root, coll)
    for k, x in enumerate((-0.6, 0.6)):
        piv = empty(f"{name}_swing{k}", (x, 0, 2.2), root, coll)
        for sx in (-1, 1):
            box(f"{name}_chain{k}{sx}", (0.015, 0.015, 1.7), (sx * 0.22, 0, -0.85), mat("#B9BEC8", metal=0.7), piv,
                bevel=0, coll=coll)
        box(f"{name}_seat{k}", (0.5, 0.2, 0.05), (0, 0, -1.72), mat("#FFD23F"), piv, bevel=0.02, coll=coll)
        key(piv, 1, rot=(D(12 if k else -10), 0, 0))
        key(piv, 30, rot=(D(-12 if k else 10), 0, 0))
        key(piv, 60, rot=(D(12 if k else -10), 0, 0))
        cyclic(piv)
    return root


def kiddie_pool(name, loc, coll=None):
    """Inflatable kiddie pool (3 rings) with water and a rubber duck."""
    root = empty(name, loc, coll=coll)
    for k, col in enumerate(("#3FA9F5", "#FFFFFF", "#E84A5F")):
        t = frustum(f"{name}_ring{k}", 1.0, 1.0, 0.12, (0, 0, 0.06 + k * 0.12), mat(col, rough=0.3, spec=0.6), root,
                    verts=28, coll=coll)
    cylinder(f"{name}_water", 0.95, 0.02, (0, 0, 0.28), mat("#7FD0FF", rough=0.03, spec=1.0, alpha=0.8), root, verts=28,
             coll=coll)
    sphere(f"{name}_duck", 0.09, (0.3, 0.2, 0.33), mat("#FFD23F"), root, segs=10, coll=coll)
    return root


def dog_house(name, loc, rot_z=0.0, coll=None):
    """Dog house with a shingled roof and a water bowl."""
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    box(f"{name}_body", (1.0, 1.2, 0.8), (0, 0, 0.4), mat("#C8643C", rough=0.6, pattern="siding", pscale=0.4), root,
        bevel=0.03, coll=coll)
    gable_roof(f"{name}_roof", (1.2, 1.4), 0.5, (0, 0, 0.8), mat("#3E5A7A", rough=0.6, pattern="shingles"), root, coll)
    box(f"{name}_door", (0.4, 0.02, 0.5), (0, -0.61, 0.3), mat("#1A1A1E"), root, bevel=0, coll=coll)
    frustum(f"{name}_bowl", 0.12, 0.15, 0.08, (0.4, -0.8, 0.04), mat("#3FA9F5"), root, verts=14, coll=coll)
    return root


def lemonade_stand(name, loc, rot_z=0.0, coll=None):
    """Kid's lemonade stand: counter, LEMONADE board (3D text), striped awning, jug and cups."""
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    box(f"{name}_counter", (1.6, 0.6, 1.0), (0, 0, 0.5), mat("#FFF3A0", rough=0.6, pattern="siding", pscale=0.4), root,
        bevel=0.03, coll=coll)
    box(f"{name}_sign", (1.0, 0.03, 0.56), (0, -0.315, 0.55), mat("#FFFDF0", rough=0.6), root, bevel=0.01,
        coll=coll)
    C.text(f"{name}_signt", "LEMONADE", 0.15, (0, -0.335, 0.62), mat("#D7263D"), root, extrude=0.005, coll=coll)
    C.text(f"{name}_signp", "50c", 0.14, (0, -0.335, 0.42), mat("#2E6B4F"), root, extrude=0.005, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_post{sx}", (0.06, 0.06, 1.2), (sx * 0.75, 0.25, 1.5), mat("#FFFFFF"), root, bevel=0, coll=coll)
    for k in range(6):
        box(f"{name}_roof{k}", (1.7 / 6, 0.8, 0.05), (-0.71 + k * 1.7 / 6, 0.05, 2.12),
            mat("#E84A5F" if k % 2 else "#FFFFFF"), root, rot=(D(-12), 0, 0), bevel=0, coll=coll)
    cylinder(f"{name}_jug", 0.1, 0.28, (-0.4, 0, 1.15), mat("#FFE45C", rough=0.05, alpha=0.75, spec=1.0), root,
             verts=14, coll=coll)
    for k in range(3):
        cylinder(f"{name}_cup{k}", 0.05, 0.12, (0.1 + k * 0.15, -0.1, 1.06), mat("#FFFFFF"), root, verts=10, coll=coll)
    return root

AUTUMN = ["#E8742A", "#D9442A", "#F2B530", "#C8571E", "#E89A2A", "#B8361E"]


def pumpkin(name, loc, s=1.0, coll=None, face=False):
    """Pumpkin (face=True: jack-o'-lantern)."""
    r = root_of(name, loc, coll=coll)
    m = mat("#E8742A", rough=0.5)
    for k in range(6):
        a = k * math.pi / 3
        sp = sphere(f"{name}_lobe{k}", 0.16 * s, (math.cos(a) * 0.07 * s, math.sin(a) * 0.07 * s, 0.15 * s), m, r,
                    segs=12, coll=coll)
        sp.scale = (0.8, 0.8, 1.0)
    box(f"{name}_stem", (0.04 * s, 0.04 * s, 0.1 * s), (0, 0, 0.32 * s), mat("#5A7A2A"), r, rot=(D(12), 0, 0),
        bevel=0.01, coll=coll)
    if face:
        for sx in (-1, 1):
            cone(f"{name}_eye{sx}", 0.04 * s, 0.02 * s, (sx * 0.06 * s, -0.2 * s, 0.2 * s), mat("#2B1A0A"), r,
                 rot=(D(90), 0, 0), verts=3, coll=coll)
        box(f"{name}_mouth", (0.14 * s, 0.02 * s, 0.03 * s), (0, -0.21 * s, 0.1 * s), mat("#2B1A0A"), r, bevel=0,
            coll=coll)
    return r


def hay_bale(name, loc, rot_z=0.0, coll=None):
    """Hay bale with two ties."""
    r = root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_b", (1.0, 0.5, 0.45), (0, 0, 0.225), mat("#E8C86A", rough=0.95, noise=0.4, pattern="planks",
                                                          pscale=0.08), r, bevel=0.05, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_tie{sx}", (0.02, 0.52, 0.47), (sx * 0.25, 0, 0.225), mat("#8A5A30"), r, bevel=0, coll=coll)
    return r


def leaf_pile(name, loc, coll=None, n=26, size=0.9, seed=0):
    """Pile of autumn leaves."""
    rr = random.Random(seed)
    r = root_of(name, loc, coll=coll)
    for k in range(n):
        a, d_ = rr.uniform(0, 6.28), rr.uniform(0, size)
        z = (1 - d_ / size) * 0.35 * size
        box(f"{name}_l{k}", (0.14, 0.1, 0.01), (math.cos(a) * d_, math.sin(a) * d_, z), mat(rr.choice(AUTUMN)), r,
            rot=(rr.uniform(-0.6, 0.6), rr.uniform(-0.6, 0.6), rr.uniform(0, 6)), bevel=0, coll=coll)
    return r


def rake(name, loc, rot_z=0.0, coll=None):
    """Garden rake leaning on the ground."""
    r = root_of(name, loc, rot_z, coll=coll)
    cylinder(f"{name}_pole", 0.02, 1.6, (0, 0, 0.75), mat("#C89B5A"), r, rot=(D(20), 0, 0), verts=6, coll=coll)
    box(f"{name}_head", (0.45, 0.04, 0.03), (0, 0.28, 0.02), mat("#3FA34A"), r, bevel=0, coll=coll)
    return r


def dog(name, loc, rot_z=0.0, coll=None, col="#C8964E"):
    """Small blocky dog (corgi-like): body, legs, head ("<name>_head" pivot), snout, ears, wagging tail."""
    r = root_of(name, loc, rot_z, coll=coll)
    m = mat(col, rough=0.7, noise=0.1)
    w = mat("#FFF6E8", rough=0.7)
    box(f"{name}_body", (0.3, 0.55, 0.25), (0, 0, 0.28), m, r, bevel=0.08, coll=coll)
    box(f"{name}_chest", (0.24, 0.1, 0.2), (0, -0.26, 0.26), w, r, bevel=0.05, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_leg{sx}{sy}", (0.08, 0.08, 0.16), (sx * 0.1, sy * 0.2, 0.08), w, r, bevel=0.02, coll=coll)
    hd = root_of(f"{name}_head", (0, -0.32, 0.45), parent=r, coll=coll)
    box(f"{name}_skull", (0.24, 0.22, 0.2), (0, 0, 0), m, hd, bevel=0.06, coll=coll)
    box(f"{name}_snout", (0.12, 0.12, 0.1), (0, -0.14, -0.04), w, hd, bevel=0.03, coll=coll)
    sphere(f"{name}_nose", 0.025, (0, -0.2, -0.01), mat("#141414", rough=0.2), hd, segs=8, coll=coll)
    for sx in (-1, 1):
        sphere(f"{name}_eye{sx}", 0.02, (sx * 0.06, -0.11, 0.04), mat("#141414", rough=0.1), hd, segs=8, coll=coll)
        cone(f"{name}_ear{sx}", 0.06, 0.14, (sx * 0.08, 0.02, 0.15), m, hd, verts=4, rot=(0, D(sx * 15), 0), coll=coll)
    tail = root_of(f"{name}_tailp", (0, 0.27, 0.36), parent=r, coll=coll)
    box(f"{name}_tail", (0.06, 0.06, 0.15), (0, 0.03, 0.06), m, tail, rot=(D(30), 0, 0), bevel=0.02, coll=coll)
    for f in range(1, 400, 4):
        key(tail, f, rot=(0, 0, D(30 if (f // 4) % 2 else -30)))
    return r


def slide(name, loc, rot_z=0.0, coll=None):
    """Playground slide with a tower, roof and ladder."""
    r = root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_tower", (1.2, 1.2, 0.1), (0, 0, 1.8), mat("#3F6FB5"), r, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder(f"{name}_post{sx}{sy}", 0.06, 2.6, (sx * 0.55, sy * 0.55, 1.3), mat("#D7263D"), r, verts=10,
                     coll=coll)
    cone(f"{name}_roof", 1.0, 0.8, (0, 0, 3.0), mat("#F2B530"), r, verts=4, rot=(0, 0, D(45)), coll=coll)
    box(f"{name}_chute", (0.7, 2.6, 0.06), (0, -1.7, 0.95), mat("#F2B530", rough=0.2, spec=0.8), r, rot=(D(-38), 0, 0),
        bevel=0.02, coll=coll)
    for k in range(6):
        box(f"{name}_rung{k}", (0.6, 0.05, 0.05), (0, 0.6, 0.3 + k * 0.3), mat("#5CB88A"), r, bevel=0, coll=coll)
    return r


def soccer_goal(name, loc, rot_z=0.0, coll=None):
    """Soccer goal with a see-through net."""
    r = root_of(name, loc, rot_z, coll=coll)
    w = mat("#FFFFFF", rough=0.4)
    for sx in (-1, 1):
        box(f"{name}_post{sx}", (0.1, 0.1, 2.0), (sx * 2.4, 0, 1.0), w, r, bevel=0.02, coll=coll)
    box(f"{name}_bar", (4.9, 0.1, 0.1), (0, 0, 2.0), w, r, bevel=0.02, coll=coll)
    box(f"{name}_net", (4.8, 1.2, 2.0), (0, 0.6, 1.0), mat("#FFFFFF", rough=0.8, alpha=0.25, pattern="tiles", pscale=0.08,
                                                            mortar="#FFFFFF"), r, bevel=0, coll=coll)
    return r


# =============================================================================== nature and far scenery

LEAVES = [("#4FB83E", "#3A9A30", "#7AD456"), ("#3FA83A", "#2E8530", "#6CC850"), ("#5CBF3A", "#46A02E", "#8ADC5A")]


def tree(name, loc, coll=None, kind="oak", s=1.0, seed=0, parent=None):
    """Detailed tree: kind = oak (tapered trunk, branches, 7-9 bumpy foliage clusters in 3 tones) | pine (tiers
    of bumpy cones) | birch (white trunk) | blossom (pink, petals on the ground). Pink blossom trees behind a
    character can read as an effect cloud: keep them away from story effects."""
    r = random.Random(seed)
    root = empty(name, loc, parent, coll)
    bark = mat("#6E4A2C", rough=0.85, noise=0.2)
    if kind == "pine":
        frustum(f"{name}_trunk", 0.22 * s, 0.12 * s, 2.2 * s, (0, 0, 1.1 * s), bark, root, verts=8, coll=coll)
        g = [mat("#2E7A40", rough=0.8, noise=0.15), mat("#25683A", rough=0.8), mat("#3A8C4A", rough=0.8)]
        for k in range(4):
            c = cone(f"{name}_tier{k}", (1.9 - k * 0.42) * s, 2.0 * s, (0, 0, (2.3 + k * 1.15) * s), g[k % 3], root,
                     verts=10, coll=coll)
            bumpy(c, 0.12 * s, 0.4)
        return root
    if kind == "birch":
        bark = mat("#F2F0EA", rough=0.7, noise=0.3)
    frustum(f"{name}_trunk", 0.3 * s, 0.18 * s, 3.2 * s, (0, 0, 1.6 * s), bark, root, verts=10, coll=coll)
    for k in range(3):        # branches
        a = r.uniform(0, 2 * math.pi)
        tube(f"{name}_br{k}", (0, 0, (2.4 + k * 0.3) * s),
             (math.cos(a) * 1.0 * s, math.sin(a) * 1.0 * s, (3.4 + k * 0.3) * s), 0.09 * s, bark, root, coll, verts=8)
    if kind == "blossom":
        cols = ("#FFB3CF", "#FF8FB5", "#FFD6E6")
    elif kind == "birch":
        cols = ("#A8D84A", "#8CC23A", "#C8EC6A")
    else:
        cols = LEAVES[seed % len(LEAVES)]
    ms = [mat(cols[0], rough=0.75, noise=0.2), mat(cols[1], rough=0.75, noise=0.15), mat(cols[2], rough=0.7)]
    tex = bpy.data.textures.get("tree_tex") or bpy.data.textures.new("tree_tex", "CLOUDS")
    tex.noise_scale = 0.4
    blobs = [(0, 0, 4.4, 1.9, 0)]
    for k in range(r.randint(6, 8)):
        a = r.uniform(0, 2 * math.pi)
        d_ = r.uniform(0.8, 1.4)
        z = r.uniform(3.4, 5.4)
        blobs.append((math.cos(a) * d_, math.sin(a) * d_, z, r.uniform(1.0, 1.45), 1 if z < 4.2 else (2 if z > 4.9 else 0)))
    for k, (dx, dy, dz, rad, mi) in enumerate(blobs):
        sp = sphere(f"{name}_leaf{k}", rad * s, (dx * s, dy * s, dz * s), ms[mi], root, coll=coll, segs=18)
        mod = sp.modifiers.new("bumps", "DISPLACE")
        mod.texture = tex
        mod.strength = 0.3 * s
        mod.mid_level = 0.5
    if kind == "blossom":
        for k in range(10):
            sphere(f"{name}_petal{k}", 0.08 * s, (r.uniform(-1.6, 1.6) * s, r.uniform(-1.6, 1.6) * s, 0.03),
                   ms[0], root, segs=6, coll=coll).scale = (1, 1, 0.2)
    return root


def puffy_tree(name, loc, coll, s=1.0, seed=0):
    """Round bumpy cartoon tree (foliage balls with relief), bright green."""
    rr = random.Random(seed)
    root = empty(name, loc, coll=coll)
    trunk = mat("#7A4E2C", rough=0.8, noise=0.15)
    box(f"{name}_trunk", (0.55 * s, 0.55 * s, 3.4 * s), (0, 0, 1.7 * s), trunk, root, bevel=0.08, coll=coll)
    leaf = mat("#3FBF3A", rough=0.75, noise=0.25, name="puffy_leaf")
    tex = bpy.data.textures.get("puffy_tex") or bpy.data.textures.new("puffy_tex", "CLOUDS")
    tex.noise_scale = 0.35
    for k, (dx, dy, dz, rad) in enumerate(((0, 0, 4.4, 1.9), (0.9, 0.4, 3.9, 1.35), (-0.8, -0.5, 3.9, 1.4),
                                           (0.2, -0.9, 5.2, 1.2), (-0.3, 0.8, 5.0, 1.25))):
        sp = sphere(f"{name}_leaf{k}", rad * s * rr.uniform(0.9, 1.1), (dx * s, dy * s, dz * s), leaf, root,
                    coll=coll, segs=20)
        mod = sp.modifiers.new("bumps", "DISPLACE")
        mod.texture = tex
        mod.strength = 0.25 * s
        mod.mid_level = 0.5
    return root


def willow(name, loc, coll, s=1.0, seed=0):
    """Weeping willow (tall drooping foliage) for river banks and parks."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    frustum(f"{name}_trunk", 0.5 * s, 0.3 * s, 5.0 * s, (0, 0, 2.5 * s), mat("#6A5040", rough=0.9), root, verts=10,
            coll=coll)
    for k in range(9):
        a = k * 0.7
        sp = sphere(f"{name}_c{k}", r.uniform(1.6, 2.2) * s, (math.cos(a) * 1.8 * s, math.sin(a) * 1.8 * s,
                    (4.6 + r.uniform(-0.8, 0.6)) * s), mat(r.choice(["#7AB04A", "#8AC05A", "#6AA040"]), rough=0.85),
                    root, segs=12, coll=coll)
        sp.scale = (1.0, 1.0, 1.6)
    return root


def tree_lo(name, loc, coll=None, kind="round", s=1.0, col=None):
    """Cheap far tree (hills, horizon rows): one cone or one ball + trunk. Hundreds of them stay fast."""
    root = empty(name, loc, coll=coll)
    box(f"{name}_t", (0.4 * s, 0.4 * s, 2.0 * s), (0, 0, 1.0 * s), mat("#5A3A22", rough=0.9), root, bevel=0, coll=coll)
    if kind == "pine":
        c = cone(f"{name}_c", 1.6 * s, 4.6 * s, (0, 0, 3.6 * s), mat(col or "#2E7A40", rough=0.85, noise=0.15), root,
                 verts=8, coll=coll)
    else:
        c = sphere(f"{name}_c", 1.8 * s, (0, 0, 3.4 * s), mat(col or "#4FA83E", rough=0.85, noise=0.2), root, segs=12,
                   coll=coll)
        c.scale = (1, 1, 0.9)
    return root


def bush(name, loc, coll=None, s=1.0, seed=0, flowers=None):
    """Bumpy bush (3 balls); flowers = list of colours to dot it with flowers."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    m = mat("#2E8B3E", rough=0.85, noise=0.2)
    m2 = mat("#3FA34A", rough=0.85)
    for k in range(3):
        sp = sphere(f"{name}_b{k}", r.uniform(0.45, 0.65) * s, (r.uniform(-0.4, 0.4) * s, r.uniform(-0.3, 0.3) * s,
                                                                 0.35 * s), r.choice([m, m2]), root, segs=14, coll=coll)
        sp.scale = (1, 1, 0.75)
        bumpy(sp, 0.08 * s, 0.25)
    if flowers:
        for k in range(8):
            sphere(f"{name}_f{k}", 0.06 * s, (r.uniform(-0.6, 0.6) * s, r.uniform(-0.5, 0.5) * s, r.uniform(0.4, 0.8) * s),
                   mat(r.choice(flowers)), root, segs=6, coll=coll)
    return root


def mountain(name, loc, rad, h, col, coll, seed=0, snow=False):
    """Low-poly mountain or hill (radius rad, height h); snow=True adds a bumpy white cap. Ring them around the
    town at 450-800 m so no shot ever shows an empty horizon."""
    r = random.Random(seed)
    n = 11
    vs = [(0, 0, h)]
    for k in range(n):
        a = k * 2 * math.pi / n
        rr = rad * 0.5 * r.uniform(0.75, 1.2)
        vs.append((math.cos(a) * rr, math.sin(a) * rr, h * r.uniform(0.45, 0.6)))
    for k in range(n):
        a = (k + 0.5) * 2 * math.pi / n
        rr = rad * r.uniform(0.85, 1.15)
        vs.append((math.cos(a) * rr, math.sin(a) * rr, 0))
    fs = []
    for k in range(n):
        fs.append((0, 1 + k, 1 + (k + 1) % n))
        fs.append((1 + k, 1 + n + k, 1 + (k + 1) % n))
        fs.append((1 + (k + 1) % n, 1 + n + k, 1 + n + (k + 1) % n))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = loc
    me.materials.append(mat(col, rough=0.95, noise=0.15))
    if snow:
        c = cone(f"{name}_snow", rad * 0.22, h * 0.28, (loc[0], loc[1], loc[2] + h * 0.86), mat("#F4F8FF", rough=0.7),
                 None, verts=11, coll=coll)
        bumpy(c, h * 0.02, 0.5)
    return ob


def far_house(name, loc, rot_z, coll, seed=0):
    """Far house (hills, back streets): volume + roof + windows in varied colours, very few objects."""
    r = random.Random(seed)
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    w, d, h = r.uniform(7, 10), r.uniform(6, 8), r.choice([3.2, 6.0])
    box(f"{name}_b", (w, d, h + 1.5), (0, 0, (h - 1.5) / 2 + 0.0), mat(r.choice(PASTEL), rough=0.7), root, bevel=0.05,
        coll=coll)
    gable_roof(f"{name}_r", (w + 0.8, d + 0.9), r.uniform(2.2, 3.4), (0, 0, h), mat(r.choice(ROOFS), rough=0.7), root,
               coll)
    for k in range(2 if h < 4 else 4):
        x = (-w / 4 if k % 2 == 0 else w / 4)
        z = 1.6 if k < 2 else 4.4
        box(f"{name}_w{k}", (1.2, 0.1, 1.2), (x, -d / 2 - 0.03, z), mat("#2F6FE0", rough=0.05, spec=1.0), root,
            bevel=0.02, coll=coll)
    return root


def water_tower(name, loc, coll=None, label="", color="#C8322E"):
    """Town water tower on 4 legs (about 32 m tall) with the town name on the tank: a landmark seen from afar."""
    P = name
    root = empty(f"{P}", (loc[0], loc[1], 0), coll=coll)
    for k in range(4):
        a = D(45 + k * 90)
        b = cylinder(f"{P}_leg{k}", 0.35, 22.0, (math.cos(a) * 4.0, math.sin(a) * 4.0, 11.0),
                     mat("#9A3A2A", metal=0.4), root, verts=10, coll=coll)
    cylinder(f"{P}_tank", 7.0, 7.0, (0, 0, 25.5), mat(color, rough=0.4, metal=0.3), root, verts=28, coll=coll)
    cone(f"{P}_cap", 7.4, 3.0, (0, 0, 30.5), mat("#9A2A22", rough=0.4, metal=0.3), root, verts=28, coll=coll)
    cylinder(f"{P}_walk", 7.6, 0.2, (0, 0, 22.0), mat("#2A2A30", metal=0.6), root, verts=28, coll=coll)
    if label:
        # the text is flat: keep it short (<= 12 letters) so it stays on the front of the round tank
        C.text(f"{P}_txt", label, 1.5, (0, -7.05, 25.5), mat("#FFFFFF"), root, rot=(D(90), 0, 0), coll=coll)
    return root


def bird_flock(name, center, coll=None, n=7, seed=3, speed=(0.25, 0.08), f_end=240):
    """V-shaped flock of birds crossing the sky (wings flapping in a loop), speed in m per frame."""
    r = random.Random(seed)
    root = empty(name, center, coll=coll)
    m = mat("#2B2B30", rough=0.8)
    for k in range(n):
        off = (abs(k - n // 2) * 1.2, (k - n // 2) * 1.4, r.uniform(-0.3, 0.3))
        b = empty(f"{name}_b{k}", off, root, coll)
        box(f"{name}_body{k}", (0.12, 0.4, 0.1), (0, 0, 0), m, b, bevel=0.03, coll=coll)
        for sx in (-1, 1):
            w = empty(f"{name}_w{k}{sx}", (sx * 0.05, 0, 0), b, coll)
            box(f"{name}_wing{k}{sx}", (0.5, 0.18, 0.02), (sx * 0.25, 0, 0), m, w, bevel=0, coll=coll)
            ph = r.randint(0, 6)
            key(w, 1 + ph, rot=(0, D(-35 * sx), 0))
            key(w, 6 + ph, rot=(0, D(30 * sx), 0))
            key(w, 11 + ph, rot=(0, D(-35 * sx), 0))
            cyclic(w)
    key(root, 1, loc=center)
    key(root, f_end, loc=(center[0] + speed[0] * f_end, center[1] + speed[1] * f_end, center[2]))
    linear(root)
    return root


def hot_air_balloon(name, loc, coll=None, cols=("#E84A5F", "#FFD23F"), s=1.0, drift=(0.02, 0.01, 0.01), f_end=600):
    """Hot-air balloon (two-colour gores, basket, ropes) drifting slowly."""
    root = empty(name, loc, coll=coll)
    for k in range(8):       # envelope in two-colour gores
        a = k * math.pi / 4
        sp = sphere(f"{name}_env{k}", 5.0 * s, (0, 0, 0), mat(cols[k % 2], rough=0.5), root, segs=20, coll=coll)
        sp.scale = (0.32, 1.0, 1.15)
        sp.rotation_euler = (0, 0, a)
    frustum(f"{name}_skirt", 1.4 * s, 2.4 * s, 2.0 * s, (0, 0, -6.4 * s), mat(cols[0], rough=0.5), root, verts=16,
            coll=coll)
    box(f"{name}_basket", (1.4 * s, 1.4 * s, 1.0 * s), (0, 0, -9.5 * s), mat("#A97A4A", rough=0.8, pattern="tiles",
                                                                        pscale=0.15), root, bevel=0.1 * s, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_rope{sx}{sy}", (0.04 * s, 0.04 * s, 2.6 * s), (sx * 0.8 * s, sy * 0.8 * s, -8.0 * s),
                mat("#3A2A1C"), root, bevel=0, coll=coll)
    key(root, 1, loc=loc)
    key(root, f_end, loc=(loc[0] + drift[0] * f_end, loc[1] + drift[1] * f_end, loc[2] + drift[2] * f_end))
    linear(root)
    return root


def wind_turbine(name, loc, coll=None, s=1.0, speed=1.0, rot_z=0.0):
    """White 3-blade wind turbine (about 37 m), blades turning in a loop."""
    root = empty(name, loc, coll=coll)
    root.rotation_euler = (0, 0, rot_z)
    w = mat("#F4F5FA", rough=0.4)
    frustum(f"{name}_mast", 0.9 * s, 0.45 * s, 30 * s, (0, 0, 15 * s), w, root, verts=12, coll=coll)
    box(f"{name}_nac", (1.4 * s, 3.2 * s, 1.4 * s), (0, 0.4 * s, 30.5 * s), w, root, bevel=0.4 * s, coll=coll)
    hub = empty(f"{name}_hub", (0, -1.4 * s, 30.5 * s), root, coll)
    sphere(f"{name}_cone", 0.8 * s, (0, 0, 0), w, hub, segs=12, coll=coll)
    for k in range(3):
        b = box(f"{name}_blade{k}", (1.0 * s, 0.2 * s, 13 * s), (0, 0, 6.6 * s), w, None, bevel=0.1 * s, coll=coll)
        piv = empty(f"{name}_bp{k}", (0, 0, 0), hub, coll)
        piv.rotation_euler = (0, D(120 * k), 0)
        b.parent = piv
    key(hub, 1, rot=(0, 0, 0))
    key(hub, int(120 / speed), rot=(0, D(360), 0))
    linear(hub)
    cyclic(hub)
    return root


# =============================================================================== house parts


def gable_roof(name, size, height, loc, m, parent, coll):
    """Gable roof (a prism of size (w, d) and height) with white fascia boards; the ridge runs along X."""
    w, d = size
    vs = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0),
          (-w / 2, 0, height), (w / 2, 0, height)]
    fs = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    ob.parent = parent
    ob.location = loc
    me.materials.append(m)
    gw = mat("#FFFFFF", rough=0.5)
    box(f"{name}_fascia", (w + 0.1, 0.18, 0.18), (0, -d / 2, loc[2] + 0.05), gw, parent, bevel=0.03, coll=coll)
    box(f"{name}_fascia2", (w + 0.1, 0.18, 0.18), (0, d / 2, loc[2] + 0.05), gw, parent, bevel=0.03, coll=coll)
    return ob


def door_unit(name, loc, rot_z, coll=None, col="#2B4A7A", sign=None, window=True):
    """Interior door: frame, panelled leaf, narrow lit window, handle; sign = optional PNG on a plate."""
    r = root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_frame", (1.3, 0.14, 2.4), (0, 0.02, 1.2), mat("#F4F1EA"), r, bevel=0.02, coll=coll)
    box(f"{name}_door", (1.1, 0.08, 2.2), (0, -0.04, 1.1), mat(col, rough=0.4), r, bevel=0.02, coll=coll)
    for k in range(2):
        box(f"{name}_panel{k}", (0.8, 0.02, 0.5), (0, -0.09, 0.45 + k * 0.6), mat(col, rough=0.3), r, bevel=0.02,
            coll=coll)
    if window:
        box(f"{name}_win", (0.25, 0.02, 0.6), (0.2, -0.09, 1.6), mat("#FFE2B0", emit="#FFD9A0", emit_strength=0.8), r,
            bevel=0, coll=coll)
    box(f"{name}_handle", (0.15, 0.06, 0.04), (-0.4, -0.12, 1.05), mat("#C9A24A", metal=0.9, rough=0.2), r,
        bevel=0.01, coll=coll)
    if sign:
        decal(f"{name}_sign", sign, (0.55, 0.28), (0, -0.1, 2.0), r, alpha=False, coll=coll)
    return r


# =============================================================================== small objects

BAGS = ["#3F6FB5", "#E84A5F", "#5CB88A", "#F2B530", "#8A4AD8", "#FF7A1A"]


def backpack(name, loc=(0, 0, 0), rot_z=0.0, col=None, parent=None, coll=None, s=1.0):
    """Backpack: rounded body, zipped front pocket, straps, handle, key ring."""
    col = col or BAGS[sum(map(ord, name)) % len(BAGS)]          # seeded by the name: same colour in every shot
    r = root_of(name, loc, rot_z, parent, coll)
    m = mat(col, rough=0.6)
    box(f"{name}_body", (0.42 * s, 0.22 * s, 0.5 * s), (0, 0, 0.25 * s), m, r, bevel=0.08 * s, coll=coll)
    box(f"{name}_pocket", (0.32 * s, 0.07 * s, 0.22 * s), (0, -0.13 * s, 0.16 * s), mat(col, rough=0.5), r,
        bevel=0.04 * s, coll=coll)
    box(f"{name}_zip", (0.3 * s, 0.075 * s, 0.015 * s), (0, -0.13 * s, 0.26 * s), mat("#2B2B30"), r, bevel=0,
        coll=coll)
    sphere(f"{name}_pull", 0.02 * s, (0.1 * s, -0.17 * s, 0.25 * s), mat("#E3C06A", metal=0.8), r, segs=8, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_strap{sx}", (0.06 * s, 0.03 * s, 0.44 * s), (sx * 0.12 * s, 0.12 * s, 0.25 * s),
            mat("#2B2B30", rough=0.6), r, bevel=0.01 * s, coll=coll)
    box(f"{name}_handle", (0.12 * s, 0.03 * s, 0.05 * s), (0, 0.05 * s, 0.52 * s), mat("#2B2B30"), r, bevel=0.01,
        coll=coll)
    sphere(f"{name}_charm", 0.035 * s, (-0.16 * s, -0.12 * s, 0.33 * s), mat(AUTUMN[len(name) % len(AUTUMN)]), r, segs=8,
           coll=coll)
    return r


def gift_box(name, loc, size=(0.5, 0.4, 0.35), paper="#3F6FB5", ribbon="#FFD23F", coll=None, parent=None,
             lid=True):
    """Gift box with ribbons and a bow; the lid is a pivot "<name>_lid" (animate it to open)."""
    root = empty(name, loc, parent, coll)
    w, d, h = size
    pm = mat(paper, rough=0.45)
    box(f"{name}_box", (w, d, h * 0.82), (0, 0, h * 0.41), pm, root, bevel=0.01, coll=coll)
    rm = mat(ribbon, rough=0.35, spec=0.6)
    box(f"{name}_ribx", (w + 0.01, 0.06, h * 0.82 + 0.01), (0, 0, h * 0.41), rm, root, bevel=0, coll=coll)
    box(f"{name}_riby", (0.06, d + 0.01, h * 0.82 + 0.01), (0, 0, h * 0.41), rm, root, bevel=0, coll=coll)
    if lid:
        piv = empty(f"{name}_lid", (0, 0, h * 0.82), root, coll)
        box(f"{name}_lidb", (w + 0.04, d + 0.04, h * 0.2), (0, 0, h * 0.08), pm, piv, bevel=0.01, coll=coll)
        box(f"{name}_lidrx", (w + 0.05, 0.06, h * 0.2 + 0.01), (0, 0, h * 0.08), rm, piv, bevel=0, coll=coll)
        box(f"{name}_lidry", (0.06, d + 0.05, h * 0.2 + 0.01), (0, 0, h * 0.08), rm, piv, bevel=0, coll=coll)
        for sx in (-1, 1):
            sp = sphere(f"{name}_bow{sx}", 0.08, (sx * 0.08, 0, h * 0.22), rm, piv, segs=12, coll=coll)
            sp.scale = (1.3, 0.6, 0.8)
    return root


def basketball(name, r=0.13, coll=None):
    """Basketball with seams, at the origin (hold() it or key it)."""
    ball = sphere(name, r, (0, 0, 0), mat("#E8742A", rough=0.55, noise=0.1), segs=20, coll=coll)
    line = mat("#3A1A0A", rough=0.6)
    for k, rot in enumerate(((0, 0, 0), (D(90), 0, 0), (0, D(90), 0))):
        t = cylinder(f"{name}_seam{k}", r * 1.005, r * 0.06, (0, 0, 0), line, ball, rot=rot, verts=28, coll=coll)
    return ball


def binoculars(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, coll=None):
    """Binoculars (eyepieces towards +Y)."""
    root = empty(name, loc, parent, coll)
    root.rotation_euler = rot
    body = mat("#1E1E24", rough=0.45)
    rub = mat("#2E2E36", rough=0.9)
    for sx in (-1, 1):
        cylinder(f"{name}_tube{sx}", 0.075 * s, 0.22 * s, (sx * 0.085 * s, -0.04 * s, 0), body, root,
                 rot=(D(90), 0, 0), verts=16, coll=coll)
        cylinder(f"{name}_grip{sx}", 0.08 * s, 0.1 * s, (sx * 0.085 * s, -0.02 * s, 0), rub, root, rot=(D(90), 0, 0),
                 verts=16, coll=coll)
        cylinder(f"{name}_lens{sx}", 0.062 * s, 0.02 * s, (sx * 0.085 * s, -0.155 * s, 0),
                 mat("#4A7FD0", rough=0.03, spec=1.0, metal=0.3), root, rot=(D(90), 0, 0), verts=16, coll=coll)
        cylinder(f"{name}_eye{sx}", 0.05 * s, 0.04 * s, (sx * 0.085 * s, 0.09 * s, 0), rub, root, rot=(D(90), 0, 0),
                 verts=14, coll=coll)
    box(f"{name}_bridge", (0.1 * s, 0.12 * s, 0.05 * s), (0, -0.02 * s, 0), body, root, bevel=0.01, coll=coll)
    cylinder(f"{name}_focus", 0.025 * s, 0.05 * s, (0, 0.02 * s, 0.04 * s), mat("#55555E", metal=0.6), root,
             rot=(0, D(90), 0), verts=10, coll=coll)
    return root


# =============================================================================== furniture


def _m():
    """Brushed metal."""
    return mat("#9AA0A8", metal=0.7, rough=0.35)


def kitchen_set(name, x, y, coll=None):
    """Kitchen along a wall (world coordinates, the counter faces -Y): base and wall cabinets with handles,
    worktop, tiled splashback, sink + tap, stove (4 burners, knobs, oven window, pan), hood, fridge with notes
    and magnets, toaster, kettle, fruit bowl, chopping board, hanging utensils."""
    blue = mat("#3F6FB5", rough=0.4)
    top = mat("#F4F1EA", rough=0.2, spec=0.7)
    gold = mat("#C9A24A", metal=0.9, rough=0.2)
    for k in range(5):
        cx = x - 3.4 + k * 0.8
        box(f"{name}_base{k}", (0.78, 0.65, 0.88), (cx, y, 0.44), blue, bevel=0.02, coll=coll)
        box(f"{name}_bh{k}", (0.18, 0.03, 0.03), (cx, y - 0.34, 0.78), gold, bevel=0, coll=coll)
        box(f"{name}_upper{k}", (0.78, 0.38, 0.7), (cx, y + 0.12, 2.25), blue, bevel=0.02, coll=coll)
        box(f"{name}_uh{k}", (0.03, 0.03, 0.18), (cx + 0.3, y - 0.08, 2.0), gold, bevel=0, coll=coll)
    box(f"{name}_top", (4.1, 0.72, 0.06), (x - 1.8, y - 0.02, 0.91), top, bevel=0.01, coll=coll)
    box(f"{name}_splash", (4.0, 0.02, 0.9), (x - 1.8, y + 0.32, 1.4), mat("#F4F1EA", rough=0.3, pattern="smalltiles",
        pscale=0.25, mortar="#B8C0CC"), bevel=0, coll=coll)
    box(f"{name}_sink", (0.7, 0.45, 0.05), (x - 2.6, y, 0.93), mat("#C8CCD4", metal=0.85, rough=0.2), bevel=0.02,
        coll=coll)
    tube(f"{name}_tap", (x - 2.6, y + 0.25, 0.94), (x - 2.6, y + 0.25, 1.25), 0.02, mat("#DDE2EA", metal=0.9), None,
            coll)
    tube(f"{name}_tap2", (x - 2.6, y + 0.25, 1.25), (x - 2.6, y + 0.05, 1.2), 0.018, mat("#DDE2EA", metal=0.9), None,
            coll)
    box(f"{name}_stove", (0.8, 0.65, 0.9), (x + 1.0, y, 0.45), mat("#F4F1EA", rough=0.3), bevel=0.02, coll=coll)
    for k in range(4):
        cylinder(f"{name}_burner{k}", 0.11, 0.02, (x + 0.8 + (k % 2) * 0.4, y - 0.12 + (k // 2) * 0.25, 0.91),
                 mat("#2B2B30"), verts=14, coll=coll)
        cylinder(f"{name}_knob{k}", 0.03, 0.03, (x + 0.7 + k * 0.2, y - 0.34, 0.8), mat("#2B2B30"),
                 rot=(D(90), 0, 0), verts=10, coll=coll)
    box(f"{name}_ovenwin", (0.5, 0.02, 0.3), (x + 1.0, y - 0.33, 0.45), mat("#2B2B30", rough=0.1, spec=0.9), bevel=0.02,
        coll=coll)
    cylinder(f"{name}_pan", 0.14, 0.06, (x + 0.8, y - 0.12, 0.95), mat("#2B2B30", metal=0.5), verts=16, coll=coll)
    box(f"{name}_panhandle", (0.25, 0.03, 0.02), (x + 0.55, y - 0.12, 0.97), mat("#2B2B30"), bevel=0, coll=coll)
    box(f"{name}_hood", (0.9, 0.5, 0.3), (x + 1.0, y + 0.08, 2.0), mat("#C8CCD4", metal=0.7, rough=0.3), bevel=0.03,
        coll=coll)
    # fridge
    fx = x + 2.1
    box(f"{name}_fridge", (0.9, 0.75, 2.0), (fx, y + 0.02, 1.0), mat("#E8ECF2", rough=0.25, spec=0.8), bevel=0.05,
        coll=coll)
    box(f"{name}_fline", (0.9, 0.02, 0.02), (fx, y - 0.37, 1.35), mat("#C8CCD4"), bevel=0, coll=coll)
    for k in range(2):
        box(f"{name}_fh{k}", (0.03, 0.04, 0.4), (fx - 0.35, y - 0.39, 1.65 - k * 0.7), mat("#C8CCD4", metal=0.8),
            bevel=0.01, coll=coll)
    for k, pc in enumerate(("#FBFAF5", "#FFF2B0", "#DDEBFF", "#FFE0EA")):
        box(f"{name}_fpaper{k}", (0.28, 0.01, 0.24), (fx - 0.15 + (k % 2) * 0.32, y - 0.37, 1.75 - (k // 2) * 0.42),
            mat(pc, rough=0.8), bevel=0, coll=coll)
        sphere(f"{name}_mag{k}", 0.025, (fx - 0.15 + (k % 2) * 0.32, y - 0.385, 1.86 - (k // 2) * 0.42),
               mat(AUTUMN[k]), segs=8, coll=coll)
    # small objects
    box(f"{name}_toaster", (0.3, 0.2, 0.2), (x - 0.4, y + 0.05, 1.04), mat("#DDE2EA", metal=0.8, rough=0.2), bevel=0.04,
        coll=coll)
    cylinder(f"{name}_kettle", 0.11, 0.2, (x - 1.0, y + 0.05, 1.04), mat("#E84A5F", rough=0.25), verts=16, coll=coll)
    frustum(f"{name}_fruitbowl", 0.12, 0.2, 0.09, (x - 1.7, y, 0.99), mat("#FFFFFF"), None, verts=16, coll=coll)
    for k, c_ in enumerate(("#D7263D", "#F2B530", "#5CB88A", "#E8742A", "#D7263D")):
        sphere(f"{name}_fruit{k}", 0.06, (x - 1.75 + (k % 3) * 0.06, y - 0.03 + (k // 3) * 0.06, 1.08), mat(c_,
                                                                                                     rough=0.35),
               segs=10, coll=coll)
    box(f"{name}_board", (0.4, 0.25, 0.03), (x - 2.1, y - 0.05, 0.95), mat("#C89B5A", rough=0.6), bevel=0.01, coll=coll)
    for k in range(4):
        box(f"{name}_utensil{k}", (0.03, 0.01, 0.3), (x - 3.2 + k * 0.12, y + 0.3, 1.6), mat("#8A5A30" if k % 2
                                                                                            else "#C8CCD4"),
            bevel=0, coll=coll)
    tube(f"{name}_rail", (x - 3.3, y + 0.31, 1.78), (x - 2.8, y + 0.31, 1.78), 0.01, mat("#C9A24A", metal=0.9), None,
            coll)


def dining(name, x, y, coll=None):
    """Round breakfast table (world coordinates): tablecloth, place mats, cereal bowls, cereal box, orange
    juice, 3 spindle chairs, pendant lamp with a point light."""
    cylinder(f"{name}_table", 0.85, 0.06, (x, y, 0.76), mat("#8A5A30", rough=0.45), verts=28, coll=coll)
    cylinder(f"{name}_cloth", 0.88, 0.01, (x, y, 0.795), mat("#FFFFFF", rough=0.8, pattern="tiles", pscale=0.12,
                                                             mortar="#E8742A"), verts=28, coll=coll)
    cylinder(f"{name}_leg", 0.08, 0.72, (x, y, 0.38), mat("#6A3E20"), verts=12, coll=coll)
    cylinder(f"{name}_foot", 0.35, 0.04, (x, y, 0.02), mat("#6A3E20"), verts=16, coll=coll)
    for k, a in enumerate((90, 210, 330)):
        px, py = x + math.cos(D(a)) * 0.55, y + math.sin(D(a)) * 0.55
        cylinder(f"{name}_mat{k}", 0.18, 0.005, (px, py, 0.802), mat(AUTUMN[k], rough=0.8), verts=16, coll=coll)
        frustum(f"{name}_bowl{k}", 0.07, 0.1, 0.06, (px, py, 0.835), mat("#FFFFFF", rough=0.3), None, verts=14, coll=coll)
        for j in range(5):
            sphere(f"{name}_cereal{k}{j}", 0.015, (px + 0.03 * math.cos(j * 1.3), py + 0.03 * math.sin(j * 1.3), 0.86),
                   mat("#E8B040"), segs=6, coll=coll)
        cx_, cy_ = x + math.cos(D(a)) * 1.25, y + math.sin(D(a)) * 1.25
        ch = root_of(f"{name}_chair{k}", (cx_, cy_, 0), D(a - 90), coll=coll)
        box(f"{name}_cseat{k}", (0.46, 0.46, 0.05), (0, 0, 0.46), mat("#C0392B", rough=0.5), ch, bevel=0.02, coll=coll)
        for j in range(3):
            box(f"{name}_cbar{k}{j}", (0.04, 0.03, 0.45), (-0.15 + j * 0.15, 0.21, 0.72), mat("#C0392B"), ch, bevel=0.005,
                coll=coll)
        box(f"{name}_ctop{k}", (0.46, 0.05, 0.06), (0, 0.21, 0.96), mat("#C0392B"), ch, bevel=0.01, coll=coll)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(f"{name}_cleg{k}{sx}{sy}", (0.04, 0.04, 0.44), (sx * 0.19, sy * 0.19, 0.22), mat("#8A2A1E"), ch,
                    bevel=0, coll=coll)
    box(f"{name}_cereal", (0.2, 0.08, 0.3), (x - 0.1, y + 0.15, 0.95), mat("#F2B530", rough=0.5), bevel=0.005, coll=coll)
    cylinder(f"{name}_juice", 0.05, 0.22, (x + 0.15, y + 0.1, 0.91), mat("#FF9A2A", rough=0.1, alpha=0.8), verts=12,
             coll=coll)
    tube(f"{name}_pendcord", (x, y, 3.0), (x, y, 2.2), 0.01, mat("#2B2B30"), None, coll)
    cone(f"{name}_pendant", 0.32, 0.3, (x, y, 2.15), mat("#E8742A", emit="#FFE7B0", emit_strength=0.3), verts=20,
         coll=coll)
    C.point(f"{name}_pendlight", (x, y, 2.0), 90, "#FFD9A0", radius=0.3)


def bookshelf(name, loc, rot_z=0.0, w=1.6, h=1.6, coll=None):
    """Bookshelf full of colourful books of varied sizes."""
    r = root_of(name, loc, rot_z, coll=coll)
    wood = mat("#8A5A30", rough=0.55, pattern="planks", pscale=0.3)
    box(f"{name}_back", (w, 0.04, h), (0, 0.2, h / 2), wood, r, bevel=0, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_side{sx}", (0.05, 0.42, h), (sx * w / 2, 0, h / 2), wood, r, bevel=0.01, coll=coll)
    n = int(h / 0.4)
    for k in range(n + 1):
        box(f"{name}_shelf{k}", (w, 0.42, 0.04), (0, 0, k * h / n), wood, r, bevel=0.005, coll=coll)
        if k < n:
            rb = random.Random(k * 7 + len(name))
            bx, j = -w / 2 + 0.08, 0
            while bx < w / 2 - 0.12:
                bw, bh = rb.uniform(0.04, 0.08), rb.uniform(0.2, 0.3)
                box(f"{name}_book{k}_{j}", (bw, 0.26, bh), (bx + bw / 2, -0.02, k * h / n + 0.025 + bh / 2),
                    mat(rb.choice(BAGS + ["#F2ECDC", "#2E6B4F"]), rough=0.6), r, bevel=0.005, coll=coll)
                bx += bw + 0.006
                j += 1
    return r


def kid_desk(name, loc, rot_z=0.0, seed=0, coll=None, bag=True):
    """Pupil's desk: top with edge, book cubby, metal legs; on top: open notebook, pencil, eraser, pouch,
    bottle; moulded chair (towards -Y) with a backpack hanging on it."""
    rr = random.Random(seed)
    r = root_of(name, loc, rot_z, coll=coll)
    top = mat("#E8C88A", rough=0.45, pattern="planks", pscale=0.25)
    box(f"{name}_top", (1.0, 0.7, 0.05), (0, 0, 0.7), top, r, bevel=0.015, coll=coll)
    box(f"{name}_edge", (1.02, 0.72, 0.02), (0, 0, 0.67), mat("#8A5A30"), r, bevel=0.005, coll=coll)
    box(f"{name}_cubby", (0.9, 0.55, 0.16), (0, 0.04, 0.58), mat("#6E7A86", metal=0.4, rough=0.4), r, bevel=0.01,
        coll=coll)
    for k in range(3):
        box(f"{name}_cbook{k}", (0.22, 0.4, 0.05), (-0.25 + k * 0.25, 0.04, 0.55 + k * 0.01),
            mat(rr.choice(BAGS), rough=0.5), r, bevel=0.005, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_leg{sx}{sy}", (0.04, 0.04, 0.56), (sx * 0.44, sy * 0.28, 0.28), _m(), r, bevel=0, coll=coll)
            box(f"{name}_foot{sx}{sy}", (0.06, 0.06, 0.03), (sx * 0.44, sy * 0.28, 0.015), mat("#2B2B30"), r,
                bevel=0.005, coll=coll)
    # on the desk
    box(f"{name}_note", (0.36, 0.26, 0.012), (-0.15, -0.05, 0.731), mat("#FBFAF5", rough=0.8), r,
        rot=(0, 0, D(rr.uniform(-12, 12))), bevel=0, coll=coll)
    for z in range(4):
        box(f"{name}_line{z}", (0.3, 0.004, 0.002), (-0.15, -0.12 + z * 0.045, 0.738), mat("#9FC3E8"), r,
            bevel=0, coll=coll)
    cylinder(f"{name}_pencil", 0.008, 0.18, (0.18, -0.1, 0.735), mat("#F2B530"), r, rot=(0, D(90), D(rr.uniform(-30, 30))),
             verts=6, coll=coll)
    box(f"{name}_eraser", (0.05, 0.03, 0.02), (0.28, 0.05, 0.735), mat("#FF8AB0"), r, bevel=0.005, coll=coll)
    box(f"{name}_pouch", (0.22, 0.08, 0.07), (0.2, 0.18, 0.76), mat(rr.choice(BAGS), rough=0.6), r, bevel=0.03,
        coll=coll)
    if rr.random() < 0.6:
        cylinder(f"{name}_bottle", 0.035, 0.18, (0.38, 0.22, 0.82), mat(rr.choice(["#3FA9F5", "#5CB88A", "#FF8AB0"]),
                                                                         rough=0.2), r, verts=12, coll=coll)
    # moulded chair
    seat = mat("#3F6FB5", rough=0.4)
    box(f"{name}_seat", (0.46, 0.42, 0.05), (0, -0.62, 0.43), seat, r, bevel=0.03, coll=coll)
    box(f"{name}_back", (0.46, 0.05, 0.36), (0, -0.84, 0.7), seat, r, rot=(D(-8), 0, 0), bevel=0.03, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_cleg{sx}{sy}", (0.03, 0.03, 0.42), (sx * 0.2, -0.62 + sy * 0.18, 0.21), _m(), r, bevel=0,
                coll=coll)
    if bag:
        backpack(f"{name}_bag", (0.0, -0.9, 0.3), 0.0, parent=r, coll=coll, s=0.8)
    return r


def sofa(name, loc, rot_z=0.0, color="#3F6FB5", coll=None, w=2.2, cushions=("#FFD23F", "#E84A5F")):
    """Sofa facing -Y: base, 3 seat cushions, backrest, arms, wooden feet, throw cushions. Sit at seat_h=0.55."""
    r = root_of(name, loc, rot_z, coll=coll)
    m = mat(color, rough=0.8, noise=0.05)
    dk = mat(hexcol_mul(color, 0.82), rough=0.8)
    box(f"{name}_base", (w, 0.9, 0.3), (0, 0, 0.28), dk, r, bevel=0.06, coll=coll)
    for k in range(3):
        box(f"{name}_seat{k}", (w / 3 - 0.04, 0.78, 0.16), (-w / 3 + k * w / 3, -0.04, 0.5), m, r, bevel=0.06,
            coll=coll)
    box(f"{name}_back", (w, 0.25, 0.6), (0, 0.33, 0.78), m, r, bevel=0.08, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_arm{sx}", (0.22, 0.9, 0.62), (sx * (w / 2 + 0.06), 0, 0.42), dk, r, bevel=0.08, coll=coll)
        for sy in (-1, 1):
            box(f"{name}_foot{sx}{sy}", (0.08, 0.08, 0.13), (sx * (w / 2 - 0.05), sy * 0.38, 0.065), mat("#6A3E20"),
                r, bevel=0.01, coll=coll)
    for k, c_ in enumerate(cushions):
        box(f"{name}_cush{k}", (0.4, 0.14, 0.38), ((-0.6 + 1.2 * k) * w / 2.2, 0.15, 0.78), mat(c_, rough=0.85), r,
            rot=(D(-12), 0, D(8 - 16 * k)), bevel=0.08, coll=coll)
    return r


def armchair(name, loc, rot_z=0.0, color="#C8643C", coll=None):
    """Armchair facing -Y (sit at seat_h=0.55)."""
    return sofa(name, loc, rot_z, color, coll, w=0.9, cushions=("#F2ECDC",))


def coffee_table(name, loc, rot_z=0.0, coll=None):
    """Low wooden table with a magazine, a mug and a remote."""
    r = root_of(name, loc, rot_z, coll=coll)
    wood = mat("#8A5A30", rough=0.45, pattern="planks", pscale=0.3)
    box(f"{name}_top", (1.2, 0.6, 0.06), (0, 0, 0.42), wood, r, bevel=0.02, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_leg{sx}{sy}", (0.06, 0.06, 0.4), (sx * 0.52, sy * 0.24, 0.2), mat("#6A3E20"), r, bevel=0.01,
                coll=coll)
    box(f"{name}_mag", (0.3, 0.22, 0.012), (-0.25, 0.02, 0.456), mat("#E84A5F", rough=0.5), r, rot=(0, 0, D(12)),
        bevel=0, coll=coll)
    cylinder(f"{name}_mug", 0.045, 0.1, (0.3, -0.05, 0.5), mat("#FFFFFF", rough=0.3), r, verts=14, coll=coll)
    box(f"{name}_remote", (0.05, 0.16, 0.025), (0.1, 0.12, 0.463), mat("#2B2B30"), r, rot=(0, 0, D(-20)), bevel=0.01,
        coll=coll)
    return r


def tv_set(name, loc, rot_z=0.0, coll=None, screen="#5AB0E8", glow=1.2):
    """TV on a low cabinet, screen facing -Y (emissive screen colour; animate it with C.key_emission)."""
    r = root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_cab", (1.8, 0.45, 0.5), (0, 0, 0.25), mat("#3A2A1E", rough=0.5), r, bevel=0.03, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_door{sx}", (0.8, 0.02, 0.38), (sx * 0.43, -0.23, 0.25), mat("#4A3626", rough=0.5), r,
            bevel=0.01, coll=coll)
    box(f"{name}_stand", (0.3, 0.2, 0.08), (0, 0, 0.54), mat("#1E1E24"), r, bevel=0.01, coll=coll)
    box(f"{name}_frame", (1.5, 0.08, 0.88), (0, 0, 1.05), mat("#16161A", rough=0.3), r, bevel=0.03, coll=coll)
    box(f"{name}_screen", (1.4, 0.01, 0.78), (0, -0.045, 1.05), mat(screen, rough=0.2, emit=screen,
        emit_strength=glow), r, bevel=0, coll=coll)
    return r


def bed(name, loc, rot_z=0.0, quilt="#5CB88A", coll=None, w=1.4, L=2.2):
    """Bed: headboard towards +Y, mattress, quilt, two pillows (lie on it at z = 0.75)."""
    r = root_of(name, loc, rot_z, coll=coll)
    wood = mat("#B07A46", rough=0.5)
    box(f"{name}_frame", (w + 0.1, L, 0.3), (0, 0, 0.25), wood, r, bevel=0.04, coll=coll)
    box(f"{name}_head", (w + 0.16, 0.12, 1.1), (0, L / 2, 0.55), wood, r, bevel=0.05, coll=coll)
    box(f"{name}_mattress", (w, L - 0.1, 0.22), (0, 0, 0.5), mat("#F4F1EA", rough=0.8), r, bevel=0.06, coll=coll)
    box(f"{name}_quilt", (w + 0.08, L * 0.68, 0.1), (0, -L * 0.15, 0.64), mat(quilt, rough=0.85, noise=0.05), r,
        bevel=0.04, coll=coll)
    for sx in (-1, 1):
        box(f"{name}_pillow{sx}", (w / 2 - 0.08, 0.4, 0.14), (sx * w / 4, L / 2 - 0.35, 0.67), mat("#FFFFFF",
            rough=0.85), r, bevel=0.06, coll=coll)
    return r


def nightstand(name, loc, rot_z=0.0, coll=None, lamp=True):
    """Bedside table with a drawer ("<name>_drawer" can slide along -Y) and a lamp."""
    r = root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_body", (0.5, 0.45, 0.55), (0, 0, 0.275), mat("#B07A46", rough=0.5), r, bevel=0.02, coll=coll)
    dr = empty(f"{name}_drawer", (0, -0.2, 0.42), r, coll)
    box(f"{name}_front", (0.44, 0.03, 0.16), (0, -0.02, 0), mat("#C8905A", rough=0.5), dr, bevel=0.01, coll=coll)
    sphere(f"{name}_knob", 0.025, (0, -0.05, 0), mat("#C9A24A", metal=0.9), dr, segs=8, coll=coll)
    if lamp:
        cylinder(f"{name}_lbase", 0.07, 0.25, (0.1, 0.05, 0.68), mat("#E8ECF2", rough=0.3), r, verts=12, coll=coll)
        frustum(f"{name}_shade", 0.16, 0.1, 0.2, (0.1, 0.05, 0.9), mat("#FFE7B0", emit="#FFE7B0", emit_strength=0.6),
                r, verts=16, coll=coll)
    return r


def rug(name, loc, size=(2.4, 1.6), col="#E8742A", border="#F2ECDC", rot_z=0.0, coll=None):
    """Rug with a border, 1 cm above the floor (never at the same height as the floor: flicker)."""
    r = root_of(name, loc, rot_z, coll=coll)
    box(f"{name}_b", (size[0], size[1], 0.012), (0, 0, 0.012), mat(border, rough=0.95), r, bevel=0, coll=coll)
    box(f"{name}_c", (size[0] - 0.24, size[1] - 0.24, 0.014), (0, 0, 0.014), mat(col, rough=0.95, noise=0.08), r,
        bevel=0, coll=coll)
    return r


def floor_lamp(name, loc, coll=None, on=True):
    """Standing lamp (point light inside the shade when on)."""
    r = root_of(name, loc, coll=coll)
    cylinder(f"{name}_base", 0.18, 0.04, (0, 0, 0.02), mat("#2B2B30", metal=0.5), r, verts=16, coll=coll)
    cylinder(f"{name}_pole", 0.02, 1.5, (0, 0, 0.77), mat("#2B2B30", metal=0.5), r, verts=8, coll=coll)
    frustum(f"{name}_shade", 0.25, 0.16, 0.3, (0, 0, 1.6), mat("#FFF1D0", emit="#FFE0A0",
            emit_strength=0.8 if on else 0.0), r, verts=18, coll=coll)
    if on:
        C.point(f"{name}_light", (loc[0], loc[1], loc[2] + 1.55), 60, "#FFD9A0", radius=0.2)
    return r


def plant_pot(name, loc, s=1.0, coll=None, seed=0):
    """Potted plant (terracotta pot, bumpy leaves)."""
    rr = random.Random(seed)
    r = root_of(name, loc, coll=coll)
    frustum(f"{name}_pot", 0.15 * s, 0.2 * s, 0.3 * s, (0, 0, 0.15 * s), mat("#C8643C", rough=0.7), r, verts=14,
            coll=coll)
    for k in range(5):
        sp = sphere(f"{name}_leaf{k}", rr.uniform(0.14, 0.2) * s, (rr.uniform(-0.1, 0.1) * s, rr.uniform(-0.1, 0.1) * s,
                    (0.4 + k * 0.08) * s), mat(rr.choice(["#3E9A3A", "#4FB83E", "#2E8530"]), rough=0.8), r, segs=10,
                    coll=coll)
        bumpy(sp, 0.03 * s, 0.2)
    return r


def picture_frame(name, loc, rot_z=0.0, size=(0.6, 0.45), png=None, coll=None, seed=0):
    """Framed picture on a wall, facing -Y (png = an image, else a simple painted landscape in blocks)."""
    rr = random.Random(seed)
    r = root_of(name, loc, rot_z, coll=coll)
    w, h = size
    box(f"{name}_frame", (w + 0.08, 0.04, h + 0.08), (0, 0, 0), mat("#C9A24A", metal=0.6, rough=0.3), r, bevel=0.01,
        coll=coll)
    if png:
        decal(f"{name}_img", png, (w, h), (0, -0.025, 0), r, alpha=False, coll=coll)
    else:
        box(f"{name}_sky", (w, 0.01, h * 0.6), (0, -0.022, h * 0.2), mat(rr.choice(["#8CCBF5", "#F2B07A"])), r,
            bevel=0, coll=coll)
        box(f"{name}_land", (w, 0.01, h * 0.4), (0, -0.022, -h * 0.3), mat(rr.choice(["#5CB043", "#3E7C59"])), r,
            bevel=0, coll=coll)
        sphere(f"{name}_sun", h * 0.1, (w * 0.25, -0.03, h * 0.25), mat("#FFD23F"), r, segs=10, coll=coll)
    return r
