"""Trusted export wrapper; runs in the local isolated Blender process."""
import json
import math
import runpy
import sys
import traceback
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

arguments = sys.argv[sys.argv.index('--') + 1:]
input_dir, output_dir = map(Path, arguments)


def quality_failure(message):
    (output_dir / 'quality_error.json').write_text(json.dumps({'error': message}), encoding='utf-8')
    raise RuntimeError(message)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
try:
    runpy.run_path(str(input_dir / 'model.py'), run_name='__generated__')
except Exception as exc:
    frames = traceback.extract_tb(exc.__traceback__)
    generated = [frame for frame in frames if Path(frame.filename).name == 'model.py']
    location = f' at model.py line {generated[-1].lineno}' if generated else ''
    quality_failure(f'Blender Python {type(exc).__name__}{location}: {str(exc)[:400]}')
bpy.context.view_layer.update()
objects = list(bpy.context.scene.objects)
if len(objects) > 128:
    raise RuntimeError('Generated scene exceeds 128 objects.')
for obj in objects:
    if obj.type not in {'MESH', 'CURVE', 'SURFACE', 'FONT'}:
        bpy.data.objects.remove(obj, do_unlink=True)
        continue
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target='MESH')

meshes = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
if not meshes or not any(len(obj.data.vertices) for obj in meshes):
    raise RuntimeError('Generated script created no mesh geometry.')
if any(not len(obj.data.polygons) for obj in meshes):
    quality_failure('Generated meshes include vertices without surface faces. Build actual solid surfaces for every planned part.')

quality = json.loads((input_dir / 'quality.json').read_text(encoding='utf-8'))
expected_parts = quality.get('expectedParts', [])
def part_key(value):
    return ''.join(character for character in value.casefold() if character.isalnum())
missing_parts = [part for part in expected_parts if not any(
    part_key(obj.name).startswith(part_key(part)) for obj in meshes)]
if missing_parts:
    quality_failure('Generated geometry is missing planned parts: ' + '; '.join(missing_parts)[:350] +
                    '. Create a named mesh or curve for each part using the exact planned name.')

# Convert evaluates modifiers. Limit final mobile rendering budget across the scene.
total = 0
for obj in meshes:
    obj.data.calc_loop_triangles()
    total += len(obj.data.loop_triangles)
if total > 30000:
    for obj in meshes:
        bpy.context.view_layer.objects.active = obj
        modifier = obj.modifiers.new('MobileTriangleBudget', 'DECIMATE')
        modifier.ratio = 28000 / total
        bpy.ops.object.modifier_apply(modifier=modifier.name)

# Repair winding and smooth curves while retaining sharp mechanical edges.
# This trusted step does not expand the generated script's permissions.
fallback_material = None
repaired_faces = 0
for obj in meshes:
    mesh = obj.data
    mesh.validate(verbose=False, clean_customdata=False)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    for face in bm.faces:
        face.smooth = True
    for edge in bm.edges:
        if edge.is_manifold and edge.calc_face_angle(0.0) >= math.radians(45):
            edge.smooth = False
    repaired_faces += len(bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    bpy.context.view_layer.objects.active = obj
    weighted = obj.modifiers.new('PreservePlanarHighlights', 'WEIGHTED_NORMAL')
    weighted.keep_sharp = True
    weighted.mode = 'FACE_AREA_WITH_ANGLE'
    bpy.ops.object.modifier_apply(modifier=weighted.name)
    mesh = obj.data
    # Missing assignments otherwise become black/undefined in some mobile viewers.
    if not mesh.materials or any(slot is None for slot in mesh.materials):
        if fallback_material is None:
            fallback_material = bpy.data.materials.new('UnspecifiedNeutral')
            fallback_material.use_nodes = True
            shader = fallback_material.node_tree.nodes.get('Principled BSDF')
            shader.inputs['Base Color'].default_value = (0.28, 0.28, 0.28, 1)
            shader.inputs['Roughness'].default_value = 0.5
        if not mesh.materials:
            mesh.materials.append(fallback_material)
        for index, material in enumerate(mesh.materials):
            if material is None:
                mesh.materials[index] = fallback_material
    if not all(math.isfinite(value) for vertex in mesh.vertices for value in vertex.co):
        raise RuntimeError('Non-finite model vertices.')

bpy.context.view_layer.update()
corners = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
if not all(math.isfinite(value) for point in corners for value in point):
    raise RuntimeError('Non-finite model coordinates.')
low = Vector(tuple(min(p[i] for p in corners) for i in range(3)))
high = Vector(tuple(max(p[i] for p in corners) for i in range(3)))
size = high - low
if max(size) <= 0.00001:
    raise RuntimeError('Model has zero size.')
# Keep inferred meters unless unreasonable; ground Z=0 and center X/Y before Y-up export.
factor = min(1.0, 2.0 / max(size))
origin = Vector(((low.x + high.x) / 2, (low.y + high.y) / 2, low.z))
for obj in meshes:
    matrix = obj.matrix_world.copy()
    obj.parent = None
    matrix.translation = (matrix.translation - origin) * factor
    for i in range(3):
        for j in range(3):
            matrix[i][j] *= factor
    obj.matrix_world = matrix
    obj.select_set(True)

bpy.ops.export_scene.gltf(
    filepath=str(output_dir / 'model.glb'), export_format='GLB', use_selection=True,
    export_apply=True, export_yup=True, export_animations=False,
    export_cameras=False, export_lights=False, export_normals=True, export_materials='EXPORT',
)
triangles = 0
for obj in meshes:
    obj.data.calc_loop_triangles()
    triangles += len(obj.data.loop_triangles)
if triangles > 30000:
    raise RuntimeError('Model could not be reduced to the triangle budget.')
(output_dir / 'metrics.json').write_text(json.dumps({
    'triangles': triangles, 'objects': len(meshes),
    'shadingProcessedFaces': repaired_faces,
    'materialCount': len({material.name for obj in meshes for material in obj.data.materials if material}),
    'modeledParts': [obj.name for obj in meshes],
    'dimensions': {'width': size.x * factor, 'height': size.z * factor, 'depth': size.y * factor},
}), encoding='utf-8')
