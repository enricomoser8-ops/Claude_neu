"""Set helpers used after the world .blend is reopened for each shot (render_shot.py, check_shots.py).

The world is built once (build_world.py -> assets/blender/<world>.blend), then every shot reopens that file and
adds its characters, camera and lights. Python references from the build are gone at that point: find objects
again BY NAME (that is why every object of a world gets a unique, meaningful name).
"""
import math

import bpy

from mathutils import Vector


def load_handles():
    """Default hook called before each shot: clears the material caches (the .blend was just reopened).
    A shots.py can define its own load_handles() returning (handles, extra) for Ctx."""
    from . import core as C
    from . import tex as T
    T._TMATS.clear()
    T._IMG.clear()
    C._MATS.clear()
    C._BOX_MESH.clear()
    return {}, {}


def obj(name):
    """The object called name, or a clear error naming what was looked for."""
    ob = bpy.data.objects.get(name)
    if ob is None:
        raise KeyError(f"object not found in the world: {name!r} (check the name used in the world module)")
    return ob


def wpos(root, lx, ly, lz=0.0):
    """World position of a point given in the LOCAL frame of root (location + rot_z only): e.g. a spot on a
    house porch, whatever the house orientation."""
    rz = root.rotation_euler[2]
    c, s = math.cos(rz), math.sin(rz)
    x0, y0, z0 = root.location
    return (x0 + lx * c - ly * s, y0 + lx * s + ly * c, z0 + lz)


def world_loc(ob):
    """World location of an object (works for children of rotated roots)."""
    return tuple(ob.matrix_world.translation) if hasattr(ob, "matrix_world") else tuple(ob.location)


def dist(a, b):
    """Distance between two points (tuples)."""
    return (Vector(a) - Vector(b)).length
