"""Globe hook: the first shot of every Short since 13.12.2026 (enno, after the analysis of all 55 Shorts: the viral
Canberra Short opened on a globe that zooms straight onto the topic).

What it shows, in one continuous shot under the hook sentence(s):
  1. frame 1: the satellite globe, the region of the story already in front (topic visible from the first frame);
  2. like Canberra: a slow push on the globe, a very fast punch-in that overshoots into the land, a snap back out to
     the region (all within 1 s), then a steady push-in that drifts to each wrong city while it is named;
  3. the place name pops in (white, dark shadow), the wrong answers pop in and get a red X exactly on the spoken word
     (two strokes of 4 frames each, a small wobble, gone after about 0.6 s), like "Sydney" / "Melbourne" in Canberra;
  4. the last frames: the camera dives into the map (accelerating), cut into the Blocktown world.
The cloud mix puts enno's start sounds on it: the ding on the first word, the riser ending 80 ms before the first
cut (= the dive), the shutter on the cut. Pops for the labels / X go into sfx_story.json (words of the hook).

The globe is built inside the shot, 2 km below the sets (K.only() hides every LOC_ collection), inside a dark
starry sphere, so nothing of the town is ever in view. Textures: assets/textures/earth_base.jpg (+ a sharp patch
earth_<key>.jpg / .json for the region), made by tools/textures/make_earth.py from NASA Blue Marble.

Use in shots.py:
    from lib import globe as G
    def s01(x):
        G.hook(x, lon=18.07, lat=59.33, view_deg=16, label_txt="STOCKHOLM", patch="stockholm",
               wrong=[dict(text="RELATIVITÄTSTHEORIE?", word="Relativitätstheorie"),
                      dict(text="PREISGELD?", word="Preisgeld")])
    wrong: dict(text, word[, occ]) floats a label in the lower half and strikes it out; with lon/lat it is a city
    dot + name at that place instead (dict(text="Istanbul", word="Istanbul", lon=28.98, lat=41.01)).
    pins: dict(text, lon, lat[, word, dot=True, off=(east, north) in frame widths, size, col]) a calm white dot +
    name (no X), e.g. a number next to a city ("15 MIO.", dot=False). Never pin the answer of the story here.
"""
import json
import math
import os

import bpy

from . import core as C
from . import kit as K

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TEX = os.path.join(ROOT, "assets", "textures")
class V3(tuple):
    """Tiny 3D vector in plain Python (no mathutils: the same code runs in Blender and in mock_check)."""

    def __new__(cls, x, y=None, z=None):
        return tuple.__new__(cls, (float(x), float(y), float(z)) if y is not None else tuple(float(a) for a in x))

    def __add__(self, o):
        return V3(self[0] + o[0], self[1] + o[1], self[2] + o[2])

    def __sub__(self, o):
        return V3(self[0] - o[0], self[1] - o[1], self[2] - o[2])

    def __mul__(self, k):
        return V3(self[0] * k, self[1] * k, self[2] * k)

    __rmul__ = __mul__

    def dot(self, o):
        return self[0] * o[0] + self[1] * o[1] + self[2] * o[2]

    def cross(self, o):
        return V3(self[1] * o[2] - self[2] * o[1], self[2] * o[0] - self[0] * o[2], self[0] * o[1] - self[1] * o[0])

    def normalized(self):
        L = math.sqrt(self.dot(self))
        return self * (1.0 / L)


def rot_z(v, a):
    c, s_ = math.cos(a), math.sin(a)
    return V3(c * v[0] - s_ * v[1], s_ * v[0] + c * v[1], v[2])


def track_quat(fwd):
    """Quaternion (w, x, y, z) that turns local +Z towards fwd with local +Y as close to world +Z as possible."""
    z = V3(fwd).normalized()
    up = V3(0, 0, 1) if abs(z[2]) < 0.999 else V3(0, 1, 0)
    x = up.cross(z).normalized()
    y = z.cross(x)
    m00, m01, m02 = x[0], y[0], z[0]                # columns = local axes in world space
    m10, m11, m12 = x[1], y[1], z[1]
    m20, m21, m22 = x[2], y[2], z[2]
    tr = m00 + m11 + m22
    if tr > 0:
        S = math.sqrt(tr + 1.0) * 2
        return (0.25 * S, (m21 - m12) / S, (m02 - m20) / S, (m10 - m01) / S)
    if m00 > m11 and m00 > m22:
        S = math.sqrt(1.0 + m00 - m11 - m22) * 2
        return ((m21 - m12) / S, 0.25 * S, (m01 + m10) / S, (m02 + m20) / S)
    if m11 > m22:
        S = math.sqrt(1.0 + m11 - m00 - m22) * 2
        return ((m02 - m20) / S, (m01 + m10) / S, 0.25 * S, (m12 + m21) / S)
    S = math.sqrt(1.0 + m22 - m00 - m11) * 2
    return ((m10 - m01) / S, (m02 + m20) / S, (m12 + m21) / S, 0.25 * S)


G0 = V3(0.0, 0.0, -2000.0)      # globe centre, far below every set
R = 10.0                               # globe radius (m)
LENS = 35
RED = "#F01414"
WHITE = "#FFFFFF"
SHADOW = "#06141C"


# ------------------------------------------------------------------------------ geometry
def lonlat_vec(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return V3(math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))


def frame_vectors(lon, lat, rz):
    """Unit vectors at (lon, lat) on the globe turned by rz about Z: normal (out), north and east (tangents)."""
    n = rot_z(lonlat_vec(lon, lat), rz)
    north = rot_z(lonlat_vec(lon, lat + 0.5), rz) - n
    north = (north - n * north.dot(n)).normalized()
    east = north.cross(n).normalized()
    return n, north, east


def view_width(h, lens=LENS):
    """Width of the ground seen from height h straight down (vertical 9:16 frame, 36 mm sensor on the height)."""
    half = math.atan(18.0 * (1080.0 / 1920.0) / lens)
    return 2.0 * h * math.tan(half)


def height_for(width, lens=LENS):
    half = math.atan(18.0 * (1080.0 / 1920.0) / lens)
    return width / (2.0 * math.tan(half))


# ------------------------------------------------------------------------------ materials
def _sock(sockets, ident):
    """Socket by its identifier (the Mix node has several sockets called "A" / "B"). Index loop with len():
    mock_check's fake socket lists have no length and are then read by key."""
    for i in range(len(sockets) if hasattr(sockets, "__len__") else 0):
        if sockets[i].identifier == ident:
            return sockets[i]
    return sockets[ident]


def _earth_mat(patch):
    m = bpy.data.materials.new("GL_earth")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    lon = N.new("ShaderNodeMath")                          # longitude (radians) = atan2(y, x)
    lon.operation = "ARCTAN2"
    L.new(sep.outputs[1], lon.inputs[0])
    L.new(sep.outputs[0], lon.inputs[1])
    ln = N.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    L.new(tc.outputs["Object"], ln.inputs[0])
    dv = N.new("ShaderNodeMath")
    dv.operation = "DIVIDE"
    L.new(sep.outputs[2], dv.inputs[0])
    L.new(ln.outputs["Value"], dv.inputs[1])
    lat = N.new("ShaderNodeMath")                          # latitude (radians) = asin(z / |p|)
    lat.operation = "ARCSINE"
    L.new(dv.outputs[0], lat.inputs[0])

    def uv(lon0, lon1, lat0, lat1):
        """(u, v) for an equirectangular image covering lon0..lon1 / lat0..lat1 (degrees)."""
        u = N.new("ShaderNodeMath")
        u.operation = "MULTIPLY_ADD"
        u.inputs[1].default_value = 180.0 / math.pi / (lon1 - lon0)
        u.inputs[2].default_value = -lon0 / (lon1 - lon0)
        L.new(lon.outputs[0], u.inputs[0])
        v = N.new("ShaderNodeMath")
        v.operation = "MULTIPLY_ADD"
        v.inputs[1].default_value = 180.0 / math.pi / (lat1 - lat0)
        v.inputs[2].default_value = -lat0 / (lat1 - lat0)
        L.new(lat.outputs[0], v.inputs[0])
        cmb = N.new("ShaderNodeCombineXYZ")
        L.new(u.outputs[0], cmb.inputs[0])
        L.new(v.outputs[0], cmb.inputs[1])
        return cmb

    base = N.new("ShaderNodeTexImage")
    base.image = bpy.data.images.load(os.path.join(TEX, "earth_base.jpg"), check_existing=True)
    base.interpolation = "Cubic"
    base.extension = "REPEAT"
    L.new(uv(-180.0, 180.0, -90.0, 90.0).outputs[0], base.inputs[0])
    col = base.outputs["Color"]
    if patch:
        b = json.load(open(os.path.join(TEX, f"earth_{patch}.json")))
        pt = N.new("ShaderNodeTexImage")
        pt.image = bpy.data.images.load(os.path.join(TEX, f"earth_{patch}.jpg"), check_existing=True)
        pt.interpolation = "Cubic"
        pt.extension = "CLIP"                              # outside the patch: alpha 0 -> the base shows
        L.new(uv(b["lon0"], b["lon1"], b["lat0"], b["lat1"]).outputs[0], pt.inputs[0])
        mix = N.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        L.new(pt.outputs["Alpha"], _sock(mix.inputs, "Factor_Float"))
        L.new(base.outputs["Color"], _sock(mix.inputs, "A_Color"))
        L.new(pt.outputs["Color"], _sock(mix.inputs, "B_Color"))
        col = _sock(mix.outputs, "Result_Color")
        mj = os.path.join(TEX, f"map_{patch}.json")
        if os.path.exists(mj):
            col = _map_look(N, L, uv, col, patch, json.load(open(mj)))
    dif = N.new("ShaderNodeBsdfDiffuse")
    em = N.new("ShaderNodeEmission")
    sh = N.new("ShaderNodeMixShader")
    sh.inputs[0].default_value = 0.78                      # mostly self-lit: the same look in every mood
    if MAP.get("on") is not None:                          # the map is flat and fully self-lit (no sun gradient)
        lit = N.new("ShaderNodeMath")
        lit.operation = "MULTIPLY_ADD"
        L.new(MAP["on"], lit.inputs[0])
        lit.inputs[1].default_value = 0.22
        lit.inputs[2].default_value = 0.78
        L.new(lit.outputs[0], sh.inputs[0])
    L.new(col, dif.inputs[0])
    L.new(col, em.inputs[0])
    L.new(dif.outputs[0], sh.inputs[1])
    L.new(em.outputs[0], sh.inputs[2])
    L.new(sh.outputs[0], out.inputs["Surface"])
    return m


MAP = {}          # the keyable map-look values of the current globe: {"on": socket, "fill": socket}


def _map_look(N, L, uv, col, patch, mb):
    """The Canberra map look (enno 16.12.): from the snap on, the country turns into a map, the sea and the
    neighbours go dark, white outline and state borders lie on top and the states fill with sand one after the
    other. Textures from tools/textures/make_map.py: map_<patch>_fill.png (RGB sand, alpha = the reveal order of
    each state, 0 outside the country) and map_<patch>_lines.png (white, alpha = lines). Two values are keyed by
    hook(): MAP["on"] 0 -> 1 (the jump at the snap) and MAP["fill"] 0 -> 1 (states appear while it rises)."""
    def math(op, a, b):
        n = N.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = float(v)
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    def mixc(fac, a, b):
        n = N.new("ShaderNodeMix")
        n.data_type = "RGBA"
        for ident, v in (("Factor_Float", fac), ("A_Color", a), ("B_Color", b)):
            if isinstance(v, tuple):
                _sock(n.inputs, ident).default_value = v
            elif isinstance(v, (int, float)):
                _sock(n.inputs, ident).default_value = float(v)
            else:
                L.new(v, _sock(n.inputs, ident))
        return _sock(n.outputs, "Result_Color")

    def tex(name, interp):
        t = N.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(TEX, name), check_existing=True)
        t.interpolation = interp
        t.extension = "CLIP"
        L.new(uv(mb["lon0"], mb["lon1"], mb["lat0"], mb["lat1"]).outputs[0], t.inputs[0])
        return t

    on = N.new("ShaderNodeValue")
    on.outputs[0].default_value = 0.0
    fill = N.new("ShaderNodeValue")
    fill.outputs[0].default_value = 0.0
    MAP["on"], MAP["fill"] = on.outputs[0], fill.outputs[0]
    fc = tex(f"map_{patch}_fill.png", "Cubic")               # sand colour with a little relief
    fc.image.alpha_mode = "CHANNEL_PACKED"                   # alpha = reveal order, not transparency: no premultiply
    fa = tex(f"map_{patch}_fill.png", "Closest")             # exact state ids (no blending across borders)
    ln = tex(f"map_{patch}_lines.png", "Linear")
    inside = math("GREATER_THAN", fa.outputs["Alpha"], 0.004)
    outside_on = math("MULTIPLY", math("SUBTRACT", 1.0, inside), on.outputs[0])
    dark = mixc(outside_on, (1.0, 1.0, 1.0, 1.0), (0.36, 0.46, 0.5, 1.0))   # dark petrol sea, dark neighbours
    mul = N.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    _sock(mul.inputs, "Factor_Float").default_value = 1.0
    L.new(col, _sock(mul.inputs, "A_Color"))
    L.new(dark, _sock(mul.inputs, "B_Color"))
    col = _sock(mul.outputs, "Result_Color")
    shown = math("MULTIPLY", math("MULTIPLY", inside, math("LESS_THAN", fa.outputs["Alpha"], fill.outputs[0])),
                 on.outputs[0])
    col = mixc(shown, col, fc.outputs["Color"])
    col = mixc(math("MULTIPLY", ln.outputs["Alpha"], on.outputs[0]), col, (1.0, 1.0, 1.0, 1.0))
    return col


def _atmo_mat():
    m = bpy.data.materials.new("GL_atmo")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    lw = N.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.35
    pw = N.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.2
    L.new(lw.outputs["Facing"], pw.inputs[0])
    em = N.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.35, 0.65, 1.0, 1)
    em.inputs[1].default_value = 2.5
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader")
    L.new(pw.outputs[0], mix.inputs[0])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    elif hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    return m


def _space_mat():
    m = bpy.data.materials.new("GL_space")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    vor = N.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 260
    mr = N.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = 0.0
    mr.inputs[2].default_value = 0.035
    mr.inputs[3].default_value = 1.0
    mr.inputs[4].default_value = 0.0
    L.new(vor.outputs["Distance"], mr.inputs[0])
    bg = N.new("ShaderNodeEmission")
    bg.inputs[0].default_value = (0.010, 0.026, 0.045, 1)
    st = N.new("ShaderNodeEmission")
    st.inputs[0].default_value = (1, 1, 1, 1)
    st.inputs[1].default_value = 1.3
    mix = N.new("ShaderNodeMixShader")
    L.new(mr.outputs[0], mix.inputs[0])
    L.new(bg.outputs[0], mix.inputs[1])
    L.new(st.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def _uv_sphere(name, r, segs, mat, parent=None, flip=False):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=r)
    # (no face flip for the space sphere: emission shows from inside too, backface culling is off)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    C._link(ob)
    if parent:
        ob.parent = parent
    me.materials.append(mat)
    if hasattr(ob, "visible_shadow"):
        ob.visible_shadow = False
    return ob


def space_world(sc):
    """A plain dark world (no sky gradient, no fog volume): only the space sphere is ever seen."""
    w = bpy.data.worlds.new("GL_world")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.010, 0.026, 0.045, 1)
    bg.inputs["Strength"].default_value = 0.5
    return w


def build_globe(patch=None):
    """Globe root (at G0), earth, atmosphere rim and the starry space around it. Returns the root."""
    root = C.empty("GL_root", tuple(G0))
    MAP.clear()
    _uv_sphere("GL_earth", R, 192, _earth_mat(patch), root)
    _uv_sphere("GL_atmo", R * 1.022, 96, _atmo_mat(), root)
    _uv_sphere("GL_space", R * 40, 48, _space_mat(), None, flip=True).location = tuple(G0)
    return root


# ------------------------------------------------------------------------------ labels and the red X
def _facing(ob, p, cam_pos):
    """Turns ob (flat in its local XY, front +Z) at p to face cam_pos, its local Y up towards world Z."""
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = track_quat(V3(cam_pos) - V3(p))


def _pop(piv, f, out=None, s=1.0):
    """Pops piv in at f (0 -> 1.08 -> 1 in 8 frames); out: gone by scaling to 0 in 5 frames from there."""
    C.key_visible(piv, 0, False)
    C.key_visible(piv, max(1, f), True)
    C.key(piv, max(1, f), scale=(0.02 * s,) * 3)
    C.key(piv, f + 5, scale=(1.08 * s,) * 3)
    C.key(piv, f + 8, scale=(s,) * 3)
    if out is not None:
        C.key(piv, out, scale=(s,) * 3)
        C.key(piv, out + 5, scale=(0.0001,) * 3)
        C.key_visible(piv, out + 6, False)


def label(name, txt, p, cam_pos, size, f, out=None, col=WHITE):
    """White text with a dark drop shadow, facing the camera, popping in at f."""
    root = C.empty(name, tuple(p))
    _facing(root, p, cam_pos)
    piv = C.empty(name + "_piv", (0, 0, 0), root)
    C.text(name + "_t", txt, size, (0, 0, size * 0.04), C.flat(col, name="GL_txt_" + col), piv, rot=(0, 0, 0),
           extrude=0.0)
    C.text(name + "_s", txt, size, (size * 0.05, -size * 0.06, 0.0), C.flat(SHADOW, alpha=0.6, name="GL_shadow"),
           piv, rot=(0, 0, 0), extrude=0.0)
    _pop(piv, f, out)
    return root


def red_x(name, p, cam_pos, size, f, hold=14):
    """Clean red X: two continuous strokes of 4 frames each, a small wobble, held `hold` frames, then gone."""
    root = C.empty(name, tuple(p))
    _facing(root, p, cam_pos)
    m = C.flat(RED, strength=1.4, name="GL_red")
    s = size / 2.0
    L_ = size * math.sqrt(2.0)
    t = size * 0.13
    for k, (start, ang) in enumerate((((-s, s), -45.0), ((s, s), -135.0))):
        piv = C.empty(f"{name}_p{k}", (start[0], start[1], size * 0.02 * (k + 1)), root)
        piv.rotation_euler = (0, 0, math.radians(ang))
        C.box(f"{name}_b{k}", (L_, t, t * 0.4), (L_ / 2.0, 0, 0), m, piv, bevel=0.0, shadow=False)
        f0 = f + 4 * k
        C.key_visible(piv, 0, False)
        C.key_visible(piv, f0, True)
        C.key(piv, f0, scale=(0.001, 1, 1))
        C.key(piv, f0 + 4, scale=(1, 1, 1))
        C.linear(piv)
    C.key(root, 1, scale=(1, 1, 1))
    C.key(root, f + 8, scale=(1, 1, 1))
    C.key(root, f + 11, scale=(1.12, 1.12, 1.12))
    C.key(root, f + 14, scale=(1, 1, 1))
    C.key(root, f + 8 + hold, scale=(1, 1, 1))
    C.key(root, f + 8 + hold + 5, scale=(0.0001,) * 3)
    C.key_visible(root, f + 8 + hold + 6, False)
    return root


def dot(name, p, cam_pos, size, f, col=WHITE, out=None):
    """A city dot: white disc with a dark rim, facing the camera."""
    root = C.empty(name, tuple(p))
    _facing(root, p, cam_pos)
    piv = C.empty(name + "_piv", (0, 0, 0), root)
    C.cylinder(name + "_rim", size * 0.62, size * 0.05, (0, 0, 0), C.flat(SHADOW, name="GL_rim"), piv,
               rot=(0, 0, 0), verts=32)
    C.cylinder(name + "_c", size * 0.45, size * 0.05, (0, 0, size * 0.04), C.flat(col, name="GL_dot_" + col), piv,
               rot=(0, 0, 0), verts=32)
    _pop(piv, f, out)
    return root


# ------------------------------------------------------------------------------ the shot
def _key_value(sock, v, f, interp):
    """Keys a Value node's output at frame f (interp: how it leaves this key)."""
    sock.default_value = v
    sock.keyframe_insert("default_value", frame=f)
    tree = getattr(sock, "id_data", None)
    ad = getattr(tree, "animation_data", None)
    try:
        path = sock.path_from_id("default_value")
    except Exception:
        path = None
    for fc in (C._fcurves(ad.action) if ad is not None and getattr(ad, "action", None) else []):
        if path and getattr(fc, "data_path", path) != path:
            continue
        for kp in fc.keyframe_points:
            if abs(kp.co[0] - f) < 0.5:
                kp.interpolation = interp


def hook(x, lon, lat, view_deg, label_txt, wrong=(), pins=(), patch=None, spin=12.0, dive=12, f_zoom=None,
         label_word=None, place_dot=False):
    """The globe hook shot (see the module doc). view_deg: how many degrees of longitude the frame shows after the
    zoom (Alps ~10, Sweden ~16, Turkey ~22). place_dot: a city (Stockholm) gets a dot in the middle with its name
    just above it, the floating wrong answers move higher. After the fast zoom the camera keeps pushing in at an
    even speed (to 0.7 of the height) up to the dive, so the hold never reads as a still. Returns (cam, target)."""
    K.only()                                        # every LOC_ set hidden: only the globe is in the shot
    C.HAZE = None                                   # (every later shot sets its own mood again)
    space_world(bpy.context.scene)
    n = x.n
    rz = math.radians(-90.0 - lon)                  # the region faces -Y
    root = build_globe(patch)
    # camera choreography copied frame by frame from the viral Canberra Short (14.12., enno: "genauso wie beim
    # Australien-Short"): 0-0.55 s the whole globe, slow push; 0.55-0.95 s a very fast punch-in that overshoots
    # deep into the land; one frame later a snap back out to the whole region; then a steady push-in that drifts
    # over to each wrong city while it is named (red X), back to the centre, and the dive.
    f_slow = 16                                     # end of the slow globe push (Canberra f0-17)
    f_punch = 28                                    # the overshoot is deepest here (Canberra f29)
    fz = f_zoom or 29                               # the snap out to the region (Canberra f30)
    f_settle = fz + 12
    C.key(root, 1, rot=(0, 0, rz + math.radians(spin)))
    C.key(root, f_punch, rot=(0, 0, rz))
    C.smooth(root)
    nrm, north, east = frame_vectors(lon, lat, rz)
    width = math.radians(view_deg) * R              # ground width at the hold
    h0 = max(R * 0.6, height_for(2.05 * R) - R)     # frame 1: the globe just fills the frame width (Canberra f0)
    h1 = height_for(width)
    fd = max(f_settle + 6, n - dive)                # the dive starts
    surf = G0 + nrm * R
    pos = lambda h, nn=nrm: tuple(G0 + nn * (R + h))   # noqa: E731
    # the drift towards each wrong city while it is named
    pans = []
    for w in wrong:
        if w.get("lon") is not None:
            fw = x.fw(w["word"], d=0.3, occ=w.get("occ", 1))
            pans.append((fw, rot_z(lonlat_vec(w["lon"], w["lat"]), rz)))

    def _ss(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    def n_at(f):
        best, nc = 0.0, nrm
        for fw, c in pans:
            wgt = 0.6 * min(_ss((f - (fw - 12)) / 10.0), 1.0 - _ss((f - (fw + 22)) / 10.0))
            if wgt > best:
                best, nc = wgt, c
        if f >= fd - 2:
            best = 0.0
        return (nrm * (1.0 - best) + nc * best).normalized()

    cam, tgt = C.camera("Cam", LENS, pos(h0), tuple(G0))
    cam.data.clip_start = 0.01
    cam.data.dof.use_dof = False
    C.key(cam, 1, loc=pos(h0))
    C.key(cam, f_slow, loc=pos(h0 * 0.8))
    C.key(cam, f_slow + 6, loc=pos(h0 * 0.36))
    C.key(cam, f_punch, loc=pos(h1 * 0.5))          # overshoot into the land (sharp land, like Canberra f29)
    C.key(cam, fz, loc=pos(h1 * 1.0))               # snap out only moderately: the land fills the frame, no globe edge
    # (enno 15.12.: at 1.6 h the whole globe came back = "zoom in, out, in again"; Canberra stays on the land)
    C.key(cam, f_settle, loc=pos(h1 * 0.96, n_at(f_settle)))
    f = f_settle + 2
    while f < fd:                                   # steady push-in (+ drift), dense linear keys
        t = (f - f_settle) / float(fd - f_settle)
        C.key(cam, f, loc=pos(h1 * (0.96 - 0.26 * t), n_at(f)))
        f += 2
    C.key(cam, fd, loc=pos(h1 * 0.7))
    C.key(cam, fd + max(2, dive // 2), loc=pos(h1 * 0.42))
    C.key(cam, n, loc=pos(R * 0.012))
    C.key(cam, n + 3, loc=pos(R * 0.004))
    for fc in C._fcurves(cam.animation_data.action):
        for kp in fc.keyframe_points:
            fr = kp.co[0]
            if abs(fr - f_punch) < 0.5:
                kp.interpolation = "CONSTANT"       # the snap out is a jump, not a move
            elif abs(fr - fz) < 0.5:
                kp.interpolation = "BEZIER"         # eases into the push-in
                kp.easing = "EASE_OUT"
            else:
                kp.interpolation = "LINEAR"         # accelerating punch, even push, accelerating dive
    if MAP.get("on") is not None:                   # Canberra: the snap lands on a MAP, the states fill one by one
        _key_value(MAP["on"], 0.0, fz - 1, "CONSTANT")
        _key_value(MAP["on"], 1.0, fz, "CONSTANT")
        _key_value(MAP["fill"], 0.0, fz, "LINEAR")
        _key_value(MAP["fill"], 1.0, fz + 14, "LINEAR")
    C.key(tgt, 1, loc=tuple(G0))
    C.key(tgt, n + 3, loc=tuple(G0))
    hold_cam = pos(h1 * 0.9)
    lift = nrm * (R * 0.004)
    tlift = nrm * (0.035 * width)                   # texts stand off the curved ground (else letters dip into it)
    # the place name (upper part of the frame, above the subtitle line)
    fl = max(fz + 2, x.fw(label_word, d=0.0)) if label_word else fz + 3
    if place_dot:
        dot("GL_place", surf + lift, hold_cam, 0.04 * width, max(2, fl), out=fd)        # gone before the dive
        label("GL_name", label_txt, surf + north * (0.085 * width) + tlift, hold_cam, 0.075 * width, max(2, fl),
              out=fd)
        slots = (0.44, 0.26)
    else:
        label("GL_name", label_txt, surf + north * (0.52 * width) + tlift, hold_cam, 0.085 * width, max(2, fl))
        slots = (0.24, 0.04)
    # wrong answers
    busy = []
    for k, w in enumerate(wrong):
        fw = x.fw(w["word"], d=0.3 + 0.3 * k, occ=w.get("occ", 1))
        if w.get("lon") is not None:
            p = G0 + rot_z(lonlat_vec(w["lon"], w["lat"]), rz) * R + lift
            fin = max(fz + 2, min(fw - 8, fz + 8))
            dot(f"GL_w{k}_dot", p, hold_cam, 0.04 * width, fin)
            pl = p + north * (0.075 * width) + tlift
            label(f"GL_w{k}", w["text"], pl, hold_cam, 0.075 * width, fin, out=fw + 8 + 18)
            red_x(f"GL_w{k}_x", pl + nrm * 0.004, hold_cam, 0.17 * width, fw)
        else:
            # above the subtitle line (60 % of the height): 0.24 / 0.04 widths above the centre; a label that is
            # already gone frees its slot again
            free = [sl for sl, until in enumerate(busy) if until < fw - 5]
            sl = free[0] if free else len(busy)
            if sl == len(busy):
                busy.append(0)
            busy[sl] = fw + 8 + 16 + 5
            p = surf + north * (slots[min(sl, 1)] * width) + tlift
            sz = min(0.07, 0.82 / (0.62 * max(1, len(w["text"])))) * width     # long words fit the frame width
            label(f"GL_w{k}", w["text"], p, hold_cam, sz, max(fz + 2, fw - 5), out=fw + 8 + 16)
            red_x(f"GL_w{k}_x", p + nrm * 0.002, hold_cam, 0.2 * width, fw)
    for k, pn in enumerate(pins):
        p = G0 + rot_z(lonlat_vec(pn["lon"], pn["lat"]), rz) * R + lift
        fp = max(fz + 2, x.fw(pn["word"], d=0.5)) if pn.get("word") else fz + 3
        if pn.get("dot", True):
            dot(f"GL_pin{k}", p, hold_cam, 0.04 * width, fp)
        off = pn.get("off", (0.0, 0.06))            # label offset (east, north) in frame widths
        label(f"GL_pin{k}_t", pn["text"], p + east * (off[0] * width) + north * (off[1] * width) + tlift, hold_cam,
              pn.get("size", 0.08) * width, fp, col=pn.get("col", WHITE))
    return cam, tgt
