"""2D textures (assets/textures/*.png, drawn by tools/textures/make_textures_*.py) used in Blender.

- decal()        : image on a plane facing -Y (faces, shop windows, labels, signs, posters)
- box_tex_mat()  : material for a block: image on the front / back / sides (projected on the block's
                   "Generated" coordinates, so no UVs needed), plain colour on top and bottom (clothes!)
- image_mat()    : image material (alpha, optional emission mask, or unlit for screens)
- fur_mat()      : fur (a strand mask -> two tones + bump), box projection; needs fur_mask.png
A missing PNG raises at load time: the fake-Blender check (mock_check.py) catches it before any render.
"""
import os

import bpy

from .core import _link, hexcol

TEX_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "textures"))
_IMG = {}
_TMATS = {}


def img(name, non_color=False):
    """Loads assets/textures/<name> once (cached)."""
    if name in _IMG and _IMG[name].name in bpy.data.images:
        return _IMG[name]
    im = bpy.data.images.load(os.path.join(TEX_DIR, name), check_existing=True)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
    _IMG[name] = im
    return im


def _plane_mesh(name, w, h):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [],
                   [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = (u, v)
    me.update()
    return me


def image_mat(png, emit_png=None, emit_strength=0.0, emit_color=None, rough=0.55, alpha=True, unlit=False,
              unlit_strength=1.0, name=None):
    """Image material (with transparency). unlit=True: the image lights itself (screens, lit windows at night).
    emit_png = an emission mask (white = glows), tinted by emit_color or by the image itself."""
    key = name or ("img", png, emit_png, emit_strength, emit_color, rough, alpha, unlit, unlit_strength)
    if key in _TMATS and _TMATS[key].name in bpy.data.materials:
        return _TMATS[key]
    m = bpy.data.materials.new(name or f"T_{os.path.splitext(png)[0]}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img(png)
    ti.interpolation = "Cubic"
    ti.extension = "CLIP" if alpha else "REPEAT"
    if unlit:
        nt.nodes.remove(b)
        out = nt.nodes.get("Material Output")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = unlit_strength
        nt.links.new(ti.outputs["Color"], em.inputs["Color"])
        if alpha:
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mx = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(ti.outputs["Alpha"], mx.inputs[0])
            nt.links.new(tr.outputs[0], mx.inputs[1])
            nt.links.new(em.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs["Surface"])
        else:
            nt.links.new(em.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
        if alpha:
            nt.links.new(ti.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Roughness"].default_value = rough
        for k in ("Specular IOR Level", "Specular"):
            if k in b.inputs:
                b.inputs[k].default_value = 0.25
                break
        if emit_png:
            te = nt.nodes.new("ShaderNodeTexImage")
            te.image = img(emit_png, non_color=True)
            te.extension = "CLIP"
            ek = "Emission Color" if "Emission Color" in b.inputs else "Emission"
            if emit_color:
                mixc = nt.nodes.new("ShaderNodeMix")
                mixc.data_type = "RGBA"
                mixc.blend_type = "MULTIPLY"
                mixc.inputs["Factor"].default_value = 1.0
                nt.links.new(te.outputs["Color"], mixc.inputs["A"])
                mixc.inputs["B"].default_value = (*hexcol(emit_color), 1)
                nt.links.new(mixc.outputs["Result"], b.inputs[ek])
            else:
                # the colour image, masked by the emission image
                mixc = nt.nodes.new("ShaderNodeMix")
                mixc.data_type = "RGBA"
                mixc.blend_type = "MULTIPLY"
                mixc.inputs["Factor"].default_value = 1.0
                nt.links.new(te.outputs["Color"], mixc.inputs["A"])
                nt.links.new(ti.outputs["Color"], mixc.inputs["B"])
                nt.links.new(mixc.outputs["Result"], b.inputs[ek])
            b.inputs["Emission Strength"].default_value = emit_strength
    if alpha and hasattr(m, "surface_render_method"):
        m.surface_render_method = "DITHERED"
    if alpha and hasattr(m, "blend_method"):
        try:
            m.blend_method = "HASHED"
        except Exception:
            pass
    _TMATS[key] = m
    return m


def decal(name, png, size, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), coll=None, shadow=False, **kw):
    """Image plane facing -Y, size = (w, h) in metres. Put it 1-3 cm in front of its support (never at the same
    depth: flicker). On the ground: rot=(D(-90), 0, angle); facing +X: rot=(0, 0, D(90)). kw go to image_mat."""
    me = _plane_mesh(name, size[0], size[1])
    me.materials.append(image_mat(png, **kw))
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    _link(ob, coll)
    if parent:
        ob.parent = parent
    if not shadow and hasattr(ob, "visible_shadow"):
        ob.visible_shadow = False
    return ob


def box_tex_mat(front, back=None, side=None, top="#888888", rough=0.65, name=None, bump=0.0):
    """Textured block: front on the -Y face, back on +Y, side on +-X, top/bottom in the `top` colour."""
    key = name or ("box", front, back, side, top, rough, bump)
    if key in _TMATS and _TMATS[key].name in bpy.data.materials:
        return _TMATS[key]
    m = bpy.data.materials.new(name or f"B_{os.path.splitext(front)[0]}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = rough
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.2
            break
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nsep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Normal"], nsep.inputs[0])

    def tex(png, u_out, flip=False):
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        if flip:
            inv = nt.nodes.new("ShaderNodeMath")
            inv.operation = "SUBTRACT"
            inv.inputs[0].default_value = 1.0
            nt.links.new(u_out, inv.inputs[1])
            nt.links.new(inv.outputs[0], comb.inputs["X"])
        else:
            nt.links.new(u_out, comb.inputs["X"])
        nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = img(png)
        ti.extension = "EXTEND"
        nt.links.new(comb.outputs[0], ti.inputs["Vector"])
        return ti.outputs["Color"]

    c_front = tex(front, sep.outputs["X"])
    c_back = tex(back or front, sep.outputs["X"], flip=True)
    c_side = tex(side or front, sep.outputs["Y"])

    def mix(fac, a, b_):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(fac, mx.inputs["Factor"])
        if isinstance(a, tuple):
            mx.inputs["A"].default_value = a
        else:
            nt.links.new(a, mx.inputs["A"])
        nt.links.new(b_, mx.inputs["B"])
        return mx.outputs["Result"]

    def thresh(val, op, t):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        n.inputs[1].default_value = t
        nt.links.new(val, n.inputs[0])
        return n.outputs[0]

    absx = nt.nodes.new("ShaderNodeMath")
    absx.operation = "ABSOLUTE"
    nt.links.new(nsep.outputs["X"], absx.inputs[0])
    absy = nt.nodes.new("ShaderNodeMath")
    absy.operation = "ABSOLUTE"
    nt.links.new(nsep.outputs["Y"], absy.inputs[0])
    # top (colour) -> sides -> front -> back
    col = mix(thresh(absx.outputs[0], "GREATER_THAN", 0.5), (*hexcol(top), 1), c_side)
    col = mix(thresh(nsep.outputs["Y"], "LESS_THAN", -0.5), col, c_front)
    col = mix(thresh(nsep.outputs["Y"], "GREATER_THAN", 0.5), col, c_back)
    nt.links.new(col, b.inputs["Base Color"])
    _TMATS[key] = m
    return m


def fur_mat(base, light, dark=None, scale=1.6, rough=0.85, name=None, emit=None):
    """Fur: strand mask (fur_mask.png) in box projection, two tones + bump."""
    key = name or ("fur", base, light, dark, scale)
    if key in _TMATS and _TMATS[key].name in bpy.data.materials:
        return _TMATS[key]
    m = bpy.data.materials.new(name or f"Fur_{base}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = rough
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.15
            break
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img("fur_mask.png", non_color=True)
    ti.projection = "BOX"
    ti.projection_blend = 0.3
    nt.links.new(mp.outputs[0], ti.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.25
    cr.elements[0].color = (*hexcol(dark or base), 1)
    cr.elements[1].position = 0.8
    cr.elements[1].color = (*hexcol(light), 1)
    mid = cr.elements.new(0.5)
    mid.color = (*hexcol(base), 1)
    nt.links.new(ti.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.03
    nt.links.new(ti.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # light coloured sheen on the edges (fur catching the light)
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = 0.6
        b.inputs["Sheen Tint"].default_value = (*hexcol(light), 1)
    if emit:
        ek = "Emission Color" if "Emission Color" in b.inputs else "Emission"
        b.inputs[ek].default_value = (*hexcol(emit[0]), 1)
        b.inputs["Emission Strength"].default_value = emit[1]
    _TMATS[key] = m
    return m
