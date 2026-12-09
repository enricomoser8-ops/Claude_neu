"""Blender building blocks (tested on Blender 4.2 to 4.5 LTS, Eevee) for blocky "In this town" videos.

Everything is built in code: bevelled blocks, plastic materials (with procedural patterns), lights, animated
cameras, rain. Conventions used by the whole kit:
- z is up, the ground is at z = 0, 1 unit = 1 metre;
- a character or a building faces -Y when rot_z = 0 (look_rot(src, dst) gives the rot_z to face dst);
- colours are hex strings ("#FFCF9E"), converted from sRGB to linear here (hexcol).
Colour management is "Standard" (not AgX / Filmic): saturated, toy-like colours.
"""
import math
import random

import bpy
from mathutils import Vector

FPS = 30
HAZE = None              # dict(start, depth, amount, color): distance haze, set by kit.mood()
AUTO_DOF = True          # background blur on close shots (lens >= 34 mm)
SHOT_N = None            # length of the current shot (kit.bind(..., no_stop_cut=True)): walks go on past the cut
SMOOTH_BEVEL = True      # rounded, smooth bevels (soft toy look); False = hard 2-segment bevels


# --------------------------------------------------------------------------- scene

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    return sc


def set_engine(sc, quality="final", fps=FPS, engine="eevee"):
    if engine == "cycles":
        _setup_cycles(sc, quality)
    else:
        for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                sc.render.engine = eng
                break
            except TypeError:
                continue
    r = sc.render
    r.fps = fps
    raytrace = False
    if quality == "preview":
        r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
        samples = 8
    elif quality == "hq":      # final quality: screen-space reflections + more samples
        r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
        samples, raytrace = 32, True
    else:
        r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
        samples = 20
    ee = sc.eevee
    for attr, val in (("taa_render_samples", samples), ("use_gtao", True), ("use_bloom", True),
                      ("gtao_distance", 1.2), ("bloom_intensity", 0.08), ("use_raytracing", raytrace),
                      ("ray_tracing_method", "SCREEN"),
                      ("use_shadows", True), ("shadow_ray_count", 1), ("shadow_step_count", 6),
                      ("volumetric_tile_size", "8"), ("use_volumetric_shadows", False),
                      ("shadow_pool_size", "1024")):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    # Saturated Roblox-like colours: Standard view transform, not AgX / Filmic
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    r.film_transparent = False
    r.use_motion_blur = quality != "preview"
    if hasattr(r, "motion_blur_shutter"):
        r.motion_blur_shutter = 0.35
    if raytrace and hasattr(ee, "ray_tracing_options"):
        try:
            ee.ray_tracing_options.resolution_scale = "2"
            ee.ray_tracing_options.use_denoise = True
        except Exception:
            pass
    # Glare (bloom) for Eevee Next, through the compositor (+ distance haze if a mood set one)
    _setup_glare(sc)


def _setup_cycles(sc, quality):
    """Fallback if Eevee will not start headless on a rented GPU machine: Cycles on the GPU."""
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type == dev_type
            break
        except Exception:
            continue
    cy = sc.cycles
    cy.device = "GPU"
    cy.samples = 12 if quality == "preview" else 40
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.05
    cy.use_denoising = True
    for den in ("OPTIX", "OPENIMAGEDENOISE"):
        try:
            cy.denoiser = den
            break
        except Exception:
            continue
    cy.max_bounces = 4
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 2
    cy.transmission_bounces = 2
    cy.volume_bounces = 0
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    sc.render.use_persistent_data = True


def _setup_glare(sc):
    try:
        sc.use_nodes = True
        nt = sc.node_tree
        nt.nodes.clear()
        rl = nt.nodes.new("CompositorNodeRLayers")
        glare = nt.nodes.new("CompositorNodeGlare")
        glare.glare_type = "FOG_GLOW"
        glare.quality = "MEDIUM"
        if hasattr(glare, "threshold"):
            glare.threshold = 1.2
        if hasattr(glare, "mix"):
            glare.mix = -0.75
        out = nt.nodes.new("CompositorNodeComposite")
        src = rl.outputs["Image"]
        if HAZE:
            # haze: blend towards the horizon colour with distance (Mist pass)
            bpy.context.view_layer.use_pass_mist = True
            w = sc.world
            if w is not None:
                w.mist_settings.start = HAZE["start"]
                w.mist_settings.depth = HAZE["depth"]
                w.mist_settings.falloff = "QUADRATIC"
            mul = nt.nodes.new("CompositorNodeMath")
            mul.operation = "MULTIPLY"
            mul.inputs[1].default_value = HAZE["amount"]
            nt.links.new(rl.outputs["Mist"], mul.inputs[0])
            mix = nt.nodes.new("CompositorNodeMixRGB")
            mix.name = "haze_mix"
            mix.inputs[2].default_value = (*hexcol(HAZE["color"]), 1)
            nt.links.new(mul.outputs[0], mix.inputs[0])
            nt.links.new(src, mix.inputs[1])
            src = mix.outputs[0]
        nt.links.new(src, glare.inputs["Image"])
        nt.links.new(glare.outputs["Image"], out.inputs["Image"])
    except Exception as e:  # the compositor API changed in Blender 5.x: carry on without glare
        print("glare skipped:", e)


def world_night(sc, color=(0.012, 0.018, 0.045), strength=1.0, fog_density=0.0,
                horizon="#3B4F9A", zenith="#070B1E", ground_col="#0C1020"):
    """Night sky gradient: bright blue-violet horizon -> almost black zenith (silhouettes stay readable).
    For day / night moods prefer kit.sky() + kit.mood()."""
    w = bpy.data.worlds.new("Night")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")          # view direction z (-1..1) -> 0..1
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    cr = ramp.color_ramp
    cr.elements[0].position = 0.47
    cr.elements[0].color = (*hexcol(ground_col), 1)
    cr.elements[1].position = 0.75
    cr.elements[1].color = (*hexcol(zenith), 1)
    e = cr.elements.new(0.515)
    e.color = (*hexcol(horizon), 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    if fog_density > 0:
        out = nt.nodes.get("World Output")
        vol = nt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Density"].default_value = fog_density
        vol.inputs["Color"].default_value = (0.55, 0.62, 0.85, 1)
        nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return w


def world_day(sc, color=(0.45, 0.62, 0.95), strength=1.0):
    return world_night(sc, color=color, strength=strength)


# --------------------------------------------------------------------------- materials

_MATS = {}


def hexcol(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    # sRGB -> linear
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


PATTERNS = {
    # name: (coordinates used, brick width, row height, row offset, mortar size)
    "siding": ("z", 60.0, 0.32, 0.0, 0.035),     # horizontal house siding
    "shingles": ("hz", 0.55, 0.32, 0.5, 0.05),   # roof shingles
    "tiles": ("xy", 1.5, 1.5, 0.0, 0.03),        # sidewalk slabs / big floor tiles
    "smalltiles": ("xy", 0.6, 0.6, 0.0, 0.04),   # indoor tiles
    "planks": ("xy", 2.2, 0.26, 0.5, 0.03),      # wooden floor, porch boards
    "bricks": ("hz", 0.5, 0.22, 0.5, 0.06),      # bricks
    "curtain": ("hz", 1.6, 3.4, 0.0, 0.07),      # glass curtain wall (panes + mullions)
    "punched": ("hz", 2.6, 3.4, 0.0, 0.95),      # windows punched in a wall (apartment blocks)
    "floors": ("z", 60.0, 3.4, 0.0, 0.1),        # floor bands on tall buildings
}


def _pattern_nodes(m, col, pattern, noise, pscale=1.0, mortar=None, glow=None):
    """Adds joints (brick pattern) + grain (noise) to the colour, with a light bump."""
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    dark = tuple(c * 0.62 for c in col)
    color_out = None
    bump_h = None
    if pattern:
        axes, bw, rh, off, mortar_size = PATTERNS[pattern]
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        if axes == "z":
            nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
        elif axes == "xy":
            nt.links.new(sep.outputs["X"], comb.inputs["X"])
            nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
        else:   # "hz": horizontal (x + y) and vertical (z)
            add = nt.nodes.new("ShaderNodeMath")
            add.operation = "ADD"
            nt.links.new(sep.outputs["X"], add.inputs[0])
            nt.links.new(sep.outputs["Y"], add.inputs[1])
            nt.links.new(add.outputs[0], comb.inputs["X"])
            nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = off
        br.inputs["Scale"].default_value = 1.0 / pscale
        br.inputs["Mortar Size"].default_value = mortar_size
        br.inputs["Mortar Smooth"].default_value = 0.3
        br.inputs["Brick Width"].default_value = bw
        br.inputs["Row Height"].default_value = rh
        br.inputs["Bias"].default_value = 0.0
        br.inputs["Color1"].default_value = (*col, 1)
        br.inputs["Color2"].default_value = (*(c * 0.93 for c in col), 1)
        br.inputs["Mortar"].default_value = (*(hexcol(mortar) if mortar else dark), 1)
        nt.links.new(comb.outputs[0], br.inputs["Vector"])
        color_out = br.outputs["Color"]
        bump_h = br.outputs["Fac"]
        if glow:
            # windows lit at night (about one in two): emission = (1 - joint) x random x "glow" value node
            rnd = nt.nodes.new("ShaderNodeTexBrick")
            rnd.offset = off
            rnd.inputs["Scale"].default_value = 1.0 / pscale
            for k_, v_ in (("Mortar Size", 0.0), ("Brick Width", bw), ("Row Height", rh), ("Bias", 0.0)):
                rnd.inputs[k_].default_value = v_
            rnd.inputs["Color1"].default_value = (0, 0, 0, 1)
            rnd.inputs["Color2"].default_value = (1, 1, 1, 1)
            nt.links.new(comb.outputs[0], rnd.inputs["Vector"])
            gt = nt.nodes.new("ShaderNodeMath")
            gt.operation = "GREATER_THAN"
            gt.inputs[1].default_value = 0.66
            nt.links.new(rnd.outputs["Color"], gt.inputs[0])
            inv = nt.nodes.new("ShaderNodeMath")
            inv.operation = "SUBTRACT"
            inv.inputs[0].default_value = 1.0
            nt.links.new(br.outputs["Fac"], inv.inputs[1])
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            nt.links.new(inv.outputs[0], mul.inputs[0])
            nt.links.new(gt.outputs[0], mul.inputs[1])
            val = nt.nodes.new("ShaderNodeValue")
            val.name = "glow"
            val.outputs[0].default_value = 0.0
            mul2 = nt.nodes.new("ShaderNodeMath")
            mul2.operation = "MULTIPLY"
            nt.links.new(mul.outputs[0], mul2.inputs[0])
            nt.links.new(val.outputs[0], mul2.inputs[1])
            ek = "Emission Color" if "Emission Color" in b.inputs else "Emission"
            b.inputs[ek].default_value = (*hexcol(glow), 1)
            nt.links.new(mul2.outputs[0], b.inputs["Emission Strength"])
    if noise > 0:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 6.0
        nz.inputs["Detail"].default_value = 4.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.35
        mr.inputs["From Max"].default_value = 0.65
        mr.inputs["To Max"].default_value = noise
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
        if color_out is not None:
            nt.links.new(color_out, mix.inputs["A"])
        else:
            mix.inputs["A"].default_value = (*col, 1)
        mix.inputs["B"].default_value = (*(c * 0.72 for c in col), 1)
        color_out = mix.outputs["Result"]
    if color_out is not None:
        nt.links.new(color_out, b.inputs["Base Color"])
    if bump_h is not None:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        bump.inputs["Distance"].default_value = 0.02
        bump.invert = True
        nt.links.new(bump_h, bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])


def mat(color, rough=0.45, metal=0.0, emit=None, emit_strength=0.0, name=None, alpha=1.0, spec=0.35,
        pattern=None, noise=0.0, pscale=1.0, mortar=None, glow=None):
    """Plastic material (hex colour or linear tuple), cached by parameters (same args = same material).
    pattern: siding | shingles | tiles | smalltiles | planks | bricks | curtain | punched | floors (see PATTERNS);
    pscale scales the pattern; mortar = joint colour; noise = colour grain (0 to 0.3). Light colours (snow,
    marble, white trim) should never be pure white: use an off-white and a little noise, or they burn out."""
    col = hexcol(color) if isinstance(color, str) else tuple(color)
    ecol = (hexcol(emit) if isinstance(emit, str) else tuple(emit)) if emit else None
    key = name or ("m", col, rough, metal, ecol, emit_strength, alpha, pattern, noise, pscale, mortar, glow)
    if key in _MATS and _MATS[key].name in bpy.data.materials:
        return _MATS[key]
    m = bpy.data.materials.new(name or f"M_{len(_MATS)}")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = spec
            break
    if ecol:
        ek = "Emission Color" if "Emission Color" in b.inputs else "Emission"
        b.inputs[ek].default_value = (*ecol, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
        elif hasattr(m, "blend_method"):
            m.blend_method = "BLEND"
    if pattern or noise > 0:
        try:
            _pattern_nodes(m, col, pattern, noise, pscale, mortar, glow)
        except Exception as e:   # pattern failed: keep the plain colour
            print("pattern skipped:", e)
    _MATS[key] = m
    return m


def emissive(color, strength=3.0, name=None):
    return mat(color, rough=0.5, emit=color, emit_strength=strength, name=name)


def flat(color, alpha=1.0, strength=1.0, name=None):
    """Unlit "screen" material (HUD, screens, overlays): pure emission + optional transparency."""
    col = hexcol(color) if isinstance(color, str) else tuple(color)
    key_ = name or ("flat", col, alpha, strength)
    if key_ in _MATS and _MATS[key_].name in bpy.data.materials:
        return _MATS[key_]
    m = bpy.data.materials.new(name or f"F_{len(_MATS)}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = strength
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
        elif hasattr(m, "blend_method"):
            m.blend_method = "BLEND"
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    _MATS[key_] = m
    return m


def key_flat(m, frame, strength=None, alpha=None):
    nt = m.node_tree
    if strength is not None:
        inp = next(n for n in nt.nodes if n.type == "EMISSION").inputs["Strength"]
        inp.default_value = strength
        inp.keyframe_insert("default_value", frame=frame)
    if alpha is not None:
        mix = next((n for n in nt.nodes if n.type == "MIX_SHADER"), None)
        if mix:
            mix.inputs[0].default_value = alpha
            mix.inputs[0].keyframe_insert("default_value", frame=frame)


def star_mesh(name, r_out=0.5, r_in=0.22, depth=0.08, loc=(0, 0, 0), material=None, parent=None, rot=(0, 0, 0),
              coll=None):
    """Extruded 5-pointed star, flat in the XZ plane (facing -Y)."""
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        r = r_out if k % 2 == 0 else r_in
        pts.append((r * math.cos(a), r * math.sin(a)))
    verts = [(x, -depth / 2, z) for x, z in pts] + [(x, depth / 2, z) for x, z in pts]
    verts += [(0, -depth / 2, 0), (0, depth / 2, 0)]
    cf, cb = 20, 21
    faces = []
    for k in range(10):
        k2 = (k + 1) % 10
        faces.append((cf, k2, k))
        faces.append((cb, 10 + k, 10 + k2))
        faces.append((k, k2, 10 + k2, 10 + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    _link(ob, coll)
    if parent:
        ob.parent = parent
    if material:
        me.materials.append(material)
    return ob


def key_emission(m, frame, strength):
    b = m.node_tree.nodes.get("Principled BSDF")
    inp = b.inputs["Emission Strength"]
    inp.default_value = strength
    inp.keyframe_insert("default_value", frame=frame)


# --------------------------------------------------------------------------- objects

def _link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in [x.name for x in (parent or bpy.context.scene.collection).children]:
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def empty(name, loc=(0, 0, 0), parent=None, coll=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.3
    e.location = loc
    _link(e, coll)
    if parent:
        e.parent = parent
    return e


_BOX_MESH = {}


def _unit_box_mesh(bevel):
    key = round(bevel, 3)
    if key in _BOX_MESH and _BOX_MESH[key].name in bpy.data.meshes:
        return _BOX_MESH[key]
    import bmesh
    me = bpy.data.meshes.new(f"box_{key}")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    _BOX_MESH[key] = me
    return me


def box(name, size, loc=(0, 0, 0), material=None, parent=None, rot=(0, 0, 0), bevel=0.06, coll=None,
        shadow=True):
    """Bevelled block. size = (x, y, z) in metres, loc = centre (relative to the parent).
    Never put two surfaces at the same height (z-fighting flicker): keep at least 1 cm between them."""
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    _link(ob, coll)
    if parent:
        ob.parent = parent
    if material:
        me.materials.append(material)
    smooth_ = False
    if bevel and min(size) > bevel * 2.2:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 3 if SMOOTH_BEVEL else 2
        mod.limit_method = "NONE"
        if SMOOTH_BEVEL:
            try:
                mod.harden_normals = True
            except Exception:
                pass
            smooth_ = True
    for f in me.polygons:
        f.use_smooth = smooth_
    if not shadow and hasattr(ob, "visible_shadow"):
        ob.visible_shadow = False
    return ob


def cylinder(name, radius, depth, loc=(0, 0, 0), material=None, parent=None, rot=(0, 0, 0), verts=24,
             coll=None):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=radius, radius2=radius, depth=depth)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    _link(ob, coll)
    if parent:
        ob.parent = parent
    if material:
        me.materials.append(material)
    return ob


def cone(name, radius, depth, loc=(0, 0, 0), material=None, parent=None, rot=(0, 0, 0), verts=4, coll=None):
    """Cone (4-sided pyramid by default): tip towards +Z before rotation."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=radius, radius2=0.0, depth=depth)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    _link(ob, coll)
    if parent:
        ob.parent = parent
    if material:
        me.materials.append(material)
    return ob


def sphere(name, radius, loc=(0, 0, 0), material=None, parent=None, coll=None, segs=24):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=radius)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    _link(ob, coll)
    if parent:
        ob.parent = parent
    if material:
        me.materials.append(material)
    return ob


def text(name, body, size=1.0, loc=(0, 0, 0), material=None, parent=None, rot=(math.radians(90), 0, 0),
         extrude=0.03, align="CENTER", coll=None):
    """3D text (faces -Y once rotated by the default rot). Font: the first file found in assets/fonts/
    (FONT_PREFS first), else Blender's built-in font."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = "CENTER"
    fpath = font_path()
    if fpath:
        f = bpy.data.fonts.get("KitFont") or bpy.data.fonts.load(fpath, check_existing=True)
        f.name = "KitFont"
        cu.font = f
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = rot
    _link(ob, coll)
    if parent:
        ob.parent = parent
    if material:
        cu.materials.append(material)
    return ob


# --------------------------------------------------------------------------- lights

def sun(name="Sun", strength=1.2, color="#7F98FF", rot=(math.radians(55), 0, math.radians(35)), angle=2.0):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = strength
    ld.color = hexcol(color)
    ld.angle = math.radians(angle)
    ob = bpy.data.objects.new(name, ld)
    ob.rotation_euler = rot
    _link(ob)
    return ob


def point(name, loc, power=300, color="#FFB25A", radius=0.3, shadow=False, parent=None):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = power
    ld.color = hexcol(color)
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    _link(ob)
    if parent:
        ob.parent = parent
    return ob


def spot(name, loc, rot, power=1500, color="#FFF2D6", size_deg=40, blend=0.3, shadow=True, parent=None):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = power
    ld.color = hexcol(color)
    ld.spot_size = math.radians(size_deg)
    ld.spot_blend = blend
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    _link(ob)
    if parent:
        ob.parent = parent
    return ob


def area(name, loc, rot, power=500, color="#FFFFFF", size=4.0):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power
    ld.color = hexcol(color)
    ld.size = size
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    _link(ob)
    return ob


def key_light_energy(light_ob, frame, energy):
    light_ob.data.energy = energy
    light_ob.data.keyframe_insert("energy", frame=frame)


# --------------------------------------------------------------------------- animation

def _set_interp(obj, interp="BEZIER", easing="AUTO"):
    ad = getattr(obj, "animation_data", None)
    if not ad or not ad.action:
        return
    for fc in _fcurves(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            kp.easing = easing


def _fcurves(action):
    """F-curves of an action, for 4.x (action.fcurves) and 5.x (layered actions)."""
    if hasattr(action, "fcurves") and action.fcurves is not None:
        try:
            return list(action.fcurves)
        except Exception:
            pass
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out.extend(cb.fcurves)
    return out


def key(obj, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert("location", frame=frame)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale if hasattr(scale, "__len__") else (scale, scale, scale)
        obj.keyframe_insert("scale", frame=frame)


def linear(obj):
    _set_interp(obj, "LINEAR")


def constant(obj):
    _set_interp(obj, "CONSTANT")


def smooth(obj):
    _set_interp(obj, "BEZIER", "EASE_IN_OUT")


def key_visible(obj, frame, visible):
    """Shows / hides an object (and its children) from a frame on. If the object had no visibility key yet, its
    current state is first keyed at frame 0 (otherwise it would take the new state from the very start)."""
    for o in [obj] + list(obj.children_recursive):
        if frame > 0:
            ad = o.animation_data
            has = bool(ad and ad.action and any(fc.data_path == "hide_render" for fc in _fcurves(ad.action)))
            if not has:
                o.keyframe_insert("hide_render", frame=0)
                o.keyframe_insert("hide_viewport", frame=0)
        o.hide_render = not visible
        o.hide_viewport = not visible
        o.keyframe_insert("hide_render", frame=frame)
        o.keyframe_insert("hide_viewport", frame=frame)


# --------------------------------------------------------------------------- camera

def camera(name="Cam", lens=26, loc=(0, -10, 2), target=(0, 0, 1)):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.clip_end = 3000
    cam = bpy.data.objects.new(name, cd)
    _link(cam)
    tgt = empty(name + "_target", target)
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    cam.location = loc
    bpy.context.scene.camera = cam
    if AUTO_DOF and lens >= 34:          # close-ups: blurred background
        cd.dof.use_dof = True
        cd.dof.focus_object = tgt
        cd.dof.aperture_fstop = 2.0 if lens >= 40 else 2.8
    return cam, tgt


def cam_move(cam, tgt, f0, f1, loc0, loc1, tgt0=None, tgt1=None, ease=True, lens0=None, lens1=None):
    """Camera move from f0 to f1 (position + aimed point + focal length)."""
    key(cam, f0, loc=loc0)
    key(cam, f1, loc=loc1)
    if tgt0 is not None:
        key(tgt, f0, loc=tgt0)
        key(tgt, f1, loc=tgt1 if tgt1 is not None else tgt0)
    if lens0 is not None:
        cam.data.lens = lens0
        cam.data.keyframe_insert("lens", frame=f0)
        cam.data.lens = lens1 if lens1 is not None else lens0
        cam.data.keyframe_insert("lens", frame=f1)
    if ease:
        smooth(cam)
        smooth(tgt)
    else:
        linear(cam)
        linear(tgt)


def cam_shake(cam, f0, f1, amp=0.08, freq=2):
    """Shake: noise on the camera rotation between f0 and f1 (prefer kit.shake on the TARGET: the camera uses
    a Track To constraint, so its own rotation is overridden)."""
    cam.keyframe_insert("rotation_euler", frame=f0)
    ad = cam.animation_data
    for fc in _fcurves(ad.action):
        if fc.data_path == "rotation_euler":
            n = fc.modifiers.new("NOISE")
            n.strength = amp
            n.scale = 30 / max(freq, 0.1)
            n.use_restricted_range = True
            n.frame_start = f0
            n.frame_end = f1
            n.blend_in = min(4, (f1 - f0) / 3)
            n.blend_out = min(6, (f1 - f0) / 3)


# --------------------------------------------------------------------------- rain

def rain(center=(0, 0, 25), size=60, count=6000, f_start=1, f_end=250, slant=0.25, coll=None):
    """Rain: thin streaks spread in height, falling in a loop (reliable when rendering frame by frame)."""
    import random as _r
    r = _r.Random(7)
    cx, cy, cz = center
    top = 18.0
    holder = empty("rain_holder", (cx, cy, 0), coll=coll)
    m = mat("#BFD4FF", rough=0.1, emit="#AFC6FF", emit_strength=1.2, alpha=0.6, name="rain_m")
    n = min(count, 4000)
    verts, faces = [], []
    cs, sn = math.cos(slant), math.sin(slant)
    hx, hz = 0.012, 0.35
    for _ in range(n):
        x, y = r.uniform(-size / 2, size / 2), r.uniform(-size / 2, size / 2)
        z = r.uniform(-top, 2 * top)
        k = len(verts)
        for dx, dz in ((-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz)):
            # small slanted vertical quad (one face is enough: rain is thin)
            verts.append((x + dx * cs + dz * sn, y, z - dx * sn + dz * cs))
        faces.append((k, k + 1, k + 2, k + 3))
        k2 = len(verts)
        for dy, dz in ((-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz)):
            verts.append((x + dz * sn, y + dy, z + dz * cs))
        faces.append((k2, k2 + 1, k2 + 2, k2 + 3))
    me = bpy.data.meshes.new("rain_mesh")
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new("rain", me)
    me.materials.append(m)
    _link(ob, coll)
    ob.parent = holder
    if hasattr(ob, "visible_shadow"):
        ob.visible_shadow = False
    # looping fall: drops by `top` in 12 frames, then starts again
    key(ob, 0, loc=(0, 0, 0))
    key(ob, 12, loc=(slant * 8, 0, -top))
    linear(ob)
    for fc in _fcurves(ob.animation_data.action):
        fc.modifiers.new("CYCLES")
    if f_start > 1:
        key_visible(ob, 0, False)
        key_visible(ob, f_start, True)
    return holder


def puddle(name, loc, size=(3, 2), coll=None):
    return box(name, (size[0], size[1], 0.02), loc, mat("#0E1220", rough=0.03, spec=0.9), bevel=0, coll=coll)


# --------------------------------------------------------------------------- utilities

FONT_PREFS = ("FredokaOne-Regular.ttf", "Fredoka-Bold.ttf", "Arial Rounded Bold.ttf")


def font_path():
    """Font used by text(): assets/fonts/<first of FONT_PREFS found>, else any .ttf/.otf there, else None."""
    import os
    d = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "fonts"))
    if not os.path.isdir(d):
        return None
    for nm in FONT_PREFS:
        if os.path.exists(os.path.join(d, nm)):
            return os.path.join(d, nm)
    for nm in sorted(os.listdir(d)):
        if nm.lower().endswith((".ttf", ".otf")):
            return os.path.join(d, nm)
    return None

def seeded(seed):
    return random.Random(seed)


def look_rot(src, dst):
    """Z rotation (radians) for an object at src to face dst (its front is the local -Y axis)."""
    d = Vector(tuple(dst)[:2]) - Vector(tuple(src)[:2])     # xy only: src/dst may be 2D or 3D
    return math.atan2(d.x, -d.y)
