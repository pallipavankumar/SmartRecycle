"""Exercise real Blender with bounded mesh loops and actionable runtime errors."""
import uuid

from backend import settings
from backend.errors import GenerationError
from backend.sandbox import run_blender


directory = settings.DATA_DIR / ('repair-smoke-' + uuid.uuid4().hex)
directory.mkdir()
broken = directory / 'runtime-error'
broken.mkdir()
try:
    run_blender(broken, "import bpy\nbpy.object.new('Bad', None)\n")
except GenerationError as exc:
    assert 'AttributeError' in str(exc) and 'model.py line 2' in str(exc), str(exc)
    print('Runtime error reaches repair:', str(exc))
else:
    raise AssertionError('Invalid Blender API unexpectedly succeeded.')

valid = directory / 'bounded-mesh'
valid.mkdir()
source = '''import bpy
import math
SEGMENTS = 32
verts = []
faces = []
for z in (0.0, 0.06):
    for i in range(SEGMENTS):
        angle = 2.0 * math.pi * i / SEGMENTS
        verts.append((0.03 * math.cos(angle), 0.03 * math.sin(angle), z))
for i in range(SEGMENTS):
    j = (i + 1) % SEGMENTS
    faces.append((i, j, j + SEGMENTS, i + SEGMENTS))
faces.append(tuple(reversed(tuple(range(SEGMENTS)))))
faces.append(tuple(range(SEGMENTS, SEGMENTS * 2)))
mesh = bpy.data.meshes.new('ShellMesh')
mesh.from_pydata(verts, [], faces)
obj = bpy.data.objects.new('Shell', mesh)
bpy.context.collection.objects.link(obj)
mat = bpy.data.materials.new('TranslucentShell')
mat.use_nodes = True
mat.surface_render_method = 'DITHERED'
mat.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value = 0.8
obj.data.materials.append(mat)
'''
metrics = run_blender(valid, source, expected_parts=['Shell'])
assert metrics['triangles'] > 0 and metrics['triangles'] <= 30000
print('Bounded custom mesh GLB:', metrics)
print('Integration output:', directory)
