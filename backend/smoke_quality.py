"""Actual isolated Blender quality gates; no network or stored model assets."""
import json
import struct
import uuid

from backend import settings
from backend.errors import GenerationError
from backend.sandbox import run_blender

directory = settings.DATA_DIR / ('quality-smoke-' + uuid.uuid4().hex)
directory.mkdir(parents=True)
source = '''import bpy
bpy.ops.mesh.primitive_cube_add(size=0.06, location=(0, 0, 0.03))
body = bpy.context.active_object
body.name = 'Housing'
bevel = body.modifiers.new('RoundedEdges', 'BEVEL')
bevel.width = 0.004
bevel.segments = 3
mat = bpy.data.materials.new('GreenPlastic')
mat.use_nodes = True
shader = mat.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value = (0.04, 0.2, 0.08, 1)
shader.inputs['Roughness'].default_value = 0.5
body.data.materials.append(mat)
font = bpy.data.curves.new('Lettering', 'FONT')
font.body = 'TEST'
font.size = 0.008
font.extrude = 0.0003
mark = bpy.data.objects.new('VisibleMarking', font)
bpy.context.collection.objects.link(mark)
mark.location = (-0.018, -0.031, 0.025)
mark.rotation_euler = (1.5708, 0, 0)
'''
metrics = run_blender(directory, source, expected_parts=['Housing', 'VisibleMarking'])
assert metrics['materialCount'] == 2, metrics  # Missing label material receives a defined fallback.
assert metrics['triangles'] <= 30000 and metrics['shadingProcessedFaces'] > 0, metrics
raw = (directory / 'output' / 'model.glb').read_bytes()
length = struct.unpack('<I', raw[12:16])[0]
document = json.loads(raw[20:20 + length])
assert all('NORMAL' in primitive['attributes'] for mesh in document['meshes'] for primitive in mesh['primitives'])
material = next(value for value in document['materials'] if value.get('name') == 'GreenPlastic')
color = material['pbrMetallicRoughness']['baseColorFactor']
assert all(abs(a - b) < 1e-5 for a, b in zip(color, [0.04, 0.2, 0.08, 1])), color
print('Real Blender quality/export passed:', metrics)

for name, code, expected, reason in [
    ('missing-part', "import bpy\nbpy.ops.mesh.primitive_cube_add()\nbpy.context.active_object.name = 'Housing'", ['Housing', 'Lid'], 'missing planned parts'),
    ('missing-surfaces', "import bpy\nmesh=bpy.data.meshes.new('EmptySurface')\nmesh.from_pydata([(0,0,0),(1,0,0),(0,1,0)],[],[])\nobj=bpy.data.objects.new('Housing',mesh)\nbpy.context.collection.objects.link(obj)", ['Housing'], 'without surface faces'),
]:
    folder = directory / name
    folder.mkdir()
    try:
        run_blender(folder, code, expected_parts=expected)
    except GenerationError as error:
        assert reason in str(error), str(error)
        assert not (folder / 'output' / 'model.glb').exists()
        print('Rejected incomplete geometry:', name)
    else:
        raise AssertionError('Incomplete geometry was accepted: ' + name)
