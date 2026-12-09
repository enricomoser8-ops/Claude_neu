"""Fake-Blender check, WITHOUT Blender (any computer, a few seconds): builds a world then runs every shot with a
fake "bpy" module.

    python3 tools/blender/mock_check.py --world starter_town --video videos/00-test-clip [--shots 1-3]

Catches before any render: typos, wrong arguments, objects looked up by a name that does not exist, missing
textures (run the texture script first), bad numbers (NaN, huge values), shots without a camera, a CUES / SHOTS
count mismatch, expressions a character does not have (empty face), camera-facing objects never aimed
(FX.aim_all() forgotten). It does NOT check the image (framing, light): that is check_shots.py in real Blender.
"""
import importlib
import importlib.util
import math
import os
import sys
import traceback
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


# =============================================================================== fake objects
class Any:
    """"Sponge" object: accepts everything (attributes, calls, indexing), for what needs no simulation."""

    def __init__(self, name="any"):
        object.__setattr__(self, "_d", {})
        object.__setattr__(self, "name", name)

    def __getattr__(self, k):
        if k.startswith("__"):
            raise AttributeError(k)
        v = Any(k)
        self._d[k] = v
        object.__setattr__(self, k, v)
        return v

    def __call__(self, *a, **kw):
        return Any()

    def __getitem__(self, k):
        return self._d.setdefault(("item", k), Any())

    def __setitem__(self, k, v):
        self._d[("item", k)] = v

    def __iter__(self):
        return iter([])

    def __len__(self):
        return 0

    def __bool__(self):
        return True

    def __float__(self):
        return 0.0

    def __int__(self):
        return 0

    def __index__(self):
        return 0

    def _ar(self, *a):
        return Any()

    __add__ = __radd__ = __sub__ = __rsub__ = __mul__ = __rmul__ = __truediv__ = __rtruediv__ = _ar
    __neg__ = _ar


class Vec(list):
    def __init__(self, it=(0.0, 0.0, 0.0)):
        super().__init__(float(x) for x in it)

    x = property(lambda s: s[0], lambda s, v: s.__setitem__(0, v))
    y = property(lambda s: s[1], lambda s, v: s.__setitem__(1, v))
    z = property(lambda s: s[2], lambda s, v: s.__setitem__(2, v))

    def __sub__(self, o):
        return Vec(a - b for a, b in zip(self, o))

    def __add__(self, o):
        return Vec(a + b for a, b in zip(self, o))

    def __mul__(self, k):
        return Vec(a * k for a in self)

    @property
    def length(self):
        return math.sqrt(sum(a * a for a in self))

    def normalized(self):
        L = self.length
        if L == 0:
            raise ValueError("zero-length vector (a tube from a point to the same point?)")
        return Vec(a / L for a in self)

    def rotation_difference(self, o):
        return Vec((1, 0, 0, 0))


def _check_vec(v, what):
    if isinstance(v, Any):
        return
    t = tuple(v) if hasattr(v, "__len__") else (v,)
    for a in t:
        if isinstance(a, Any):
            continue
        if not isinstance(a, (int, float)) or a != a or abs(a) > 1e6:
            raise ValueError(f"invalid {what}: {v!r}")


class Socket(Any):
    def __init__(self, name):
        super().__init__(name)
        object.__setattr__(self, "default_value", 0.0)


class SockDict:
    def __init__(self):
        self.d = {}

    def __getitem__(self, k):
        return self.d.setdefault(k, Socket(str(k)))

    def __contains__(self, k):
        return True

    def get(self, k, default=None):
        return self[k]


class Elem:
    def __init__(self, p):
        self.position = p
        self.color = (0, 0, 0, 1)


class Elems(list):
    def new(self, p):
        e = Elem(p)
        self.append(e)
        return e


class Node(Any):
    TYPES = {"ShaderNodeValToRGB": "VALTORGB", "ShaderNodeEmission": "EMISSION", "ShaderNodeMixShader": "MIX_SHADER",
             "ShaderNodeBsdfPrincipled": "BSDF_PRINCIPLED"}

    def __init__(self, idname, name=None):
        super().__init__(name or idname)
        object.__setattr__(self, "type", self.TYPES.get(idname, idname.upper()))
        object.__setattr__(self, "inputs", SockDict())
        object.__setattr__(self, "outputs", SockDict())
        if idname == "ShaderNodeValToRGB":
            cr = Any("color_ramp")
            object.__setattr__(cr, "elements", Elems([Elem(0.0), Elem(1.0)]))
            object.__setattr__(self, "color_ramp", cr)

    def __setattr__(self, k, v):
        object.__setattr__(self, k, v)


class Nodes:
    def __init__(self, defaults):
        self.items = [Node(t, n) for n, t in defaults]

    def get(self, name, default=None):
        return next((n for n in self.items if n.name == name), default)

    def new(self, idname):
        n = Node(idname)
        self.items.append(n)
        return n

    def clear(self):
        self.items = []

    def remove(self, n):
        self.items.remove(n)

    def __iter__(self):
        return iter(list(self.items))


class NodeTree(Any):
    def __init__(self, defaults):
        super().__init__("nt")
        object.__setattr__(self, "nodes", Nodes(defaults))


class Registry:
    def __init__(self, kind, factory):
        self.kind, self.factory, self.d = kind, factory, {}

    def _unique(self, name):
        if name not in self.d:
            return name
        k = 1
        while f"{name}.{k:03d}" in self.d:
            k += 1
        return f"{name}.{k:03d}"

    def new(self, name, *a, **kw):
        nm = self._unique(name)
        it = self.factory(nm, *a, **kw)
        self.d[nm] = it
        return it

    def get(self, name, default=None):
        return self.d.get(name, default)

    def __getitem__(self, name):
        if name not in self.d:
            raise KeyError(f'bpy_prop_collection[key]: key "{name}" not found ({self.kind})')
        return self.d[name]

    def __contains__(self, name):
        return (name in self.d) if isinstance(name, str) else (name in self.d.values())

    def __iter__(self):
        return iter(list(self.d.values()))

    def __len__(self):
        return len(self.d)

    def remove(self, it, **kw):
        self.d = {k: v for k, v in self.d.items() if v is not it}

    def load(self, path, check_existing=True):
        if not os.path.exists(path):
            raise FileNotFoundError(f"{self.kind} not found: {path}")
        nm = os.path.basename(path)
        if nm in self.d:
            return self.d[nm]
        return self.new(nm)


class Mesh(Any):
    def __init__(self, name):
        super().__init__(name)
        object.__setattr__(self, "materials", [])
        object.__setattr__(self, "polygons", [Any() for _ in range(6)])

    def from_pydata(self, v, e, f):
        for p in v:
            _check_vec(p, "vertex")
        object.__setattr__(self, "polygons", [Any() for _ in f])

    def __setattr__(self, k, v):
        object.__setattr__(self, k, v)


class Obj:
    def __init__(self, name, data=None):
        self.name, self.data = name, data
        self._loc, self._rot, self._scale = Vec(), Vec(), Vec((1, 1, 1))
        self._parent, self._children = None, []
        self.modifiers, self.constraints = Any("mods"), Any("cons")
        self.animation_data = None
        self.hide_render = self.hide_viewport = False
        self.props = {}
        self.visible_shadow = True
        self.empty_display_size = 1.0
        self.type = ("EMPTY" if data is None else "LIGHT" if isinstance(data, LightData) else
                     "CAMERA" if isinstance(data, CamData) else "MESH")

    location = property(lambda s: s._loc, lambda s, v: (_check_vec(v, f"location of {s.name}"),
                                                        setattr(s, "_loc", Vec(v)))[1])
    rotation_euler = property(lambda s: s._rot, lambda s, v: (_check_vec(v, f"rotation of {s.name}"),
                                                              setattr(s, "_rot", Vec(v)))[1])
    scale = property(lambda s: s._scale, lambda s, v: (_check_vec(v, f"scale of {s.name}"),
                                                       setattr(s, "_scale", Vec(v)))[1])

    @property
    def parent(self):
        return self._parent

    @parent.setter
    def parent(self, p):
        if self._parent is not None and self in self._parent._children:
            self._parent._children.remove(self)
        self._parent = p
        if p is not None:
            if not isinstance(p, Obj):
                raise TypeError(f"parent of {self.name} is not an object: {p!r}")
            p._children.append(self)

    def keys(self):
        return list(self.props.keys())

    def get(self, k, default=None):
        return self.props.get(k, default)

    def __contains__(self, k):
        return k in self.props

    @property
    def children(self):
        return list(self._children)

    @property
    def children_recursive(self):
        out = []
        for c in self._children:
            out.append(c)
            out += c.children_recursive
        return out

    @property
    def material_slots(self):
        mats = getattr(self.data, "materials", []) if self.data is not None else []
        return [types.SimpleNamespace(material=m) for m in mats]

    def keyframe_insert(self, path, frame=0, **kw):
        if self.animation_data is None:
            self.animation_data = Any("ad")
        if not isinstance(frame, (int, float)):
            raise TypeError(f"non-numeric frame for {self.name}: {frame!r}")

    def __getitem__(self, k):
        return self.props[k]

    def __setitem__(self, k, v):
        self.props[k] = v

    def get(self, k, d=None):
        return self.props.get(k, d)


class LightData(Any):
    def __init__(self, name, kind="POINT"):
        super().__init__(name)
        for k, v in (("energy", 0.0), ("color", (1, 1, 1)), ("angle", 0.0), ("shadow_soft_size", 0.1)):
            object.__setattr__(self, k, v)

    def __setattr__(self, k, v):
        object.__setattr__(self, k, v)


class CamData(Any):
    def __init__(self, name):
        super().__init__(name)
        object.__setattr__(self, "lens", 26.0)

    def __setattr__(self, k, v):
        object.__setattr__(self, k, v)

    def keyframe_insert(self, *a, **kw):
        pass


class Mat(Any):
    def __init__(self, name):
        super().__init__(name)
        object.__setattr__(self, "node_tree", NodeTree([("Principled BSDF", "ShaderNodeBsdfPrincipled"),
                                                        ("Material Output", "ShaderNodeOutputMaterial")]))

    def __setattr__(self, k, v):
        object.__setattr__(self, k, v)


class World(Any):
    def __init__(self, name):
        super().__init__(name)
        object.__setattr__(self, "node_tree", NodeTree([("Background", "ShaderNodeBackground"),
                                                        ("World Output", "ShaderNodeOutputWorld")]))

    def __setattr__(self, k, v):
        object.__setattr__(self, k, v)


class Coll:
    def __init__(self, name):
        self.name = name
        self.hide_render = self.hide_viewport = False
        self._objs, self._kids = [], []
        me = self

        class _O:
            def link(self_, ob):
                me._objs.append(ob)

            def __iter__(self_):
                return iter(me._objs)

        class _C:
            def link(self_, c):
                me._kids.append(c)

            def __iter__(self_):
                return iter(me._kids)

        self.objects, self.children = _O(), _C()


def install():
    bpy = types.ModuleType("bpy")
    data = types.SimpleNamespace()
    reg = {
        "objects": Registry("object", lambda n, d=None: Obj(n, d)),
        "meshes": Registry("mesh", lambda n, *a: Mesh(n)),
        "materials": Registry("material", lambda n: Mat(n)),
        "lights": Registry("light", lambda n, t="POINT": LightData(n, t)),
        "cameras": Registry("camera", lambda n: CamData(n)),
        "curves": Registry("curve", lambda n, t=None: Mesh(n)),
        "fonts": Registry("font", lambda n, *a: Any(n)),
        "images": Registry("image", lambda n, *a: Any(n)),
        "textures": Registry("texture", lambda n, t=None: Any(n)),
        "worlds": Registry("world", lambda n: World(n)),
        "collections": Registry("collection", lambda n: Coll(n)),
        "actions": Registry("action", lambda n: Any(n)),
    }
    for k, v in reg.items():
        setattr(data, k, v)
    bpy.data = data
    scene = Any("Scene")
    object.__setattr__(scene, "collection", Coll("Scene Collection"))
    object.__setattr__(scene, "world", None)
    bpy.context = types.SimpleNamespace(scene=scene, view_layer=Any("vl"))

    def reset(**kw):
        for r in reg.values():
            r.d.clear()
        object.__setattr__(scene, "collection", Coll("Scene Collection"))

    ops = Any("ops")
    object.__setattr__(ops.wm, "read_factory_settings", reset)
    bpy.ops = ops
    bpy.types = Any("types")
    bpy.app = types.SimpleNamespace(version=(4, 5, 0))
    sys.modules["bpy"] = bpy

    bmesh = types.ModuleType("bmesh")

    class BV:
        def __init__(self):
            self.co = Vec()

    class BM:
        def __init__(self):
            self.verts = []

        def to_mesh(self, me):
            object.__setattr__(me, "polygons", [Any() for _ in range(max(1, len(self.verts) // 2))])

        def free(self):
            pass

    def _mk(n):
        def f(bm, **kw):
            vs = [BV() for _ in range(n(kw))]
            bm.verts += vs
            return {"verts": vs, "faces": []}
        return f

    bmesh.new = BM
    bmesh.ops = types.SimpleNamespace(
        create_cube=_mk(lambda kw: 8), create_cone=_mk(lambda kw: 2 * kw.get("segments", 8)),
        create_uvsphere=_mk(lambda kw: kw.get("u_segments", 8) * kw.get("v_segments", 4)),
        create_circle=_mk(lambda kw: kw.get("segments", 8)),
        scale=lambda *a, **k: None, rotate=lambda *a, **k: None, translate=lambda *a, **k: None,
        bevel=lambda *a, **k: None, remove_doubles=lambda *a, **k: None)
    sys.modules["bmesh"] = bmesh

    mu = types.ModuleType("mathutils")
    mu.Vector = Vec

    class Matrix:
        @staticmethod
        def Rotation(*a):
            return Any("mat")

        @staticmethod
        def Translation(*a):
            return Any("mat")

    mu.Matrix = Matrix
    mu.Euler = lambda *a, **k: Vec(a[0] if a else (0, 0, 0))
    mu.noise = Any("noise")
    sys.modules["mathutils"] = mu
    return bpy, reg


# =============================================================================== run
def parse_range(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def main():
    argv = sys.argv[1:]
    arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d  # noqa: E731
    world, video = arg("--world"), arg("--video")
    if not world or not video:
        sys.exit("usage: python3 tools/blender/mock_check.py --world <world> --video videos/NN-name [--shots 1-5]")
    bpy, reg = install()
    sys.path.insert(0, HERE)
    from lib import core as C
    from lib import fx as FX
    from lib import rig as RG
    from lib.sets import load_handles as default_handles
    empty_faces = []
    _set_face = RG.Blocky.set_face

    def set_face(self, frame, expr):                 # an expression the character does not have = empty face
        if self.faces and expr not in self.faces:
            empty_faces.append(f"{self.name}: '{expr}' (has {', '.join(self.faces)})")
        return _set_face(self, frame, expr)
    RG.Blocky.set_face = set_face
    W = importlib.import_module(f"lib.{world}")
    C.reset_scene()
    try:
        W.build()
    except Exception:
        traceback.print_exc()
        print(f"\nFAILED: building the world '{world}'")
        sys.exit(1)
    n_world = len(reg["objects"])
    print(f"world {world}: {n_world} objects, {len(reg['materials'])} materials, {len(reg['images'])} images")
    snap = {k: dict(r.d) for k, r in reg.items()}
    kids = {o.name: list(o._children) for o in reg["objects"]}
    vdir = os.path.join(ROOT, video)
    spec = importlib.util.spec_from_file_location("shots", os.path.join(vdir, "shots.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ids = parse_range(arg("--shots", f"1-{len(mod.SHOTS)}"))
    if hasattr(mod, "CUES") and len(mod.CUES) != len(mod.SHOTS):
        print(f"WARNING: {len(mod.CUES)} CUES for {len(mod.SHOTS)} shots (one cue per shot, + 1 only to bound an "
              f"excerpt)")
    timing = mod.V.timing if hasattr(mod, "V") else {}
    if not timing:
        print("note: no timing.json yet (shots use 60 frames and word moments fall back to fractions)")
    short = [i for i in ids if timing.get(i, {}).get("frames", 60) < 27]
    if short:
        print(f"WARNING: shots shorter than 0.9 s: {short} (hard to read; merge or move the cue)")
    bad = 0
    for i in ids:
        for k, r in reg.items():
            r.d = dict(snap[k])
        for o in reg["objects"]:
            if o.name in kids:
                o._children = list(kids[o.name])
        C._MATS.clear()
        C._BOX_MESH.clear()
        C.HAZE = None
        try:
            FX.FACING.clear()
            empty_faces.clear()
            handles, extra = (getattr(mod, "load_handles", None) or default_handles)()
            ctx = mod.Ctx(handles, extra, int(timing.get(i, {}).get("frames", 60)))
            mod.SHOTS[i - 1](ctx)
            C.set_engine(bpy.context.scene, "hq")
            if getattr(mod, "POST_ENGINE", None):
                mod.POST_ENGINE(bpy.context.scene, "hq")
            cams = [o for o in reg["objects"] if o.type == "CAMERA"]
            if not cams:
                raise RuntimeError("no camera in this shot")
            notes = []
            if FX.FACING:
                notes.append(f"{len(FX.FACING)} camera-facing object(s) never aimed: call FX.aim_all() at the end")
            if empty_faces:
                notes.append("EMPTY FACE " + "; ".join(sorted(set(empty_faces))[:4]))
            print(f"shot {i:02d} OK  (+{len(reg['objects']) - n_world} objects)" +
                  "".join(f"\n   WARNING: {t}" for t in notes))
        except Exception:
            bad += 1
            print(f"\n----- shot {i:02d}: ERROR")
            traceback.print_exc(limit=6)
            print()
    print(f"\n{len(ids) - bad}/{len(ids)} shots without errors")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
