"""Real local Blender integration check; does not call an AI API or use a model asset."""
from pathlib import Path
from backend import settings

from backend.sandbox import run_blender, sandbox_ready

if not sandbox_ready():
    raise SystemExit('Install local Blender: python -m backend.install_blender')
directory = settings.DATA_DIR / 'blender-smoke'
directory.mkdir(exist_ok=True)
metrics = run_blender(directory, '''import bpy
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.04, depth=0.12, location=(0, 0, 0.06))
body = bpy.context.active_object
mat = bpy.data.materials.new(name="Red")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.8, 0.02, 0.02, 1)
bsdf.inputs["Roughness"].default_value = 0.4
body.data.materials.append(mat)
''')
print('Local Blender GLB export passed:', metrics)
