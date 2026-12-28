"""OpenFrame sidebar. The worker always runs in a separate Blender process."""
bl_info = {
    "name": "OpenFrame",
    "author": "HBNetoo",
    "version": (0, 2, 0),
    "blender": (4, 3, 0),
    "location": "3D Viewport > Sidebar > OpenFrame",
    "description": "Build dialogue scenes, preview shots and resume local renders",
    "category": "Animation",
}

# Allow ordinary Python tools to inspect the source tree outside Blender.
from importlib.util import find_spec

if __package__ and find_spec('bpy') is not None:
    from .panel import register, unregister
