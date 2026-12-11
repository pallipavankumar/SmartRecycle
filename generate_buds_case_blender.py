# ==============================================================================
# BLENDER PYTHON SCRIPT: ULTRA-HIGH-QUALITY TWS EARBUDS CHARGING CASE 3D MODEL
# Compatible with Blender 3.x, 4.x
# Run this inside Blender's 'Scripting' workspace (Text Editor -> Run Script)
# ==============================================================================

import bpy
import bmesh
import math
from mathutils import Vector, Euler

# 1. Clean existing scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def create_pbr_material(name, base_color, metallic=0.0, roughness=0.2, emission=None, emission_strength=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = base_color
        bsdf.inputs['Metallic'].default_value = metallic
        bsdf.inputs['Roughness'].default_value = roughness
        if emission:
            # Blender 4.0+ uses 'Emission Color', earlier uses 'Emission'
            if 'Emission Color' in bsdf.inputs:
                bsdf.inputs['Emission Color'].default_value = emission
                bsdf.inputs['Emission Strength'].default_value = emission_strength
            elif 'Emission' in bsdf.inputs:
                bsdf.inputs['Emission'].default_value = emission
                bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat

# Materials
mat_porcelain = create_pbr_material('PorcelainWhite', (0.96, 0.97, 0.99, 1.0), metallic=0.02, roughness=0.14)
mat_dock_inner = create_pbr_material('DockInner', (0.88, 0.91, 0.94, 1.0), metallic=0.05, roughness=0.35)
mat_chamber = create_pbr_material('ChamberDark', (0.12, 0.15, 0.20, 1.0), metallic=0.2, roughness=0.6)
mat_chrome = create_pbr_material('PolishedChrome', (0.85, 0.88, 0.92, 1.0), metallic=0.98, roughness=0.10)
mat_gold = create_pbr_material('GoldContacts', (1.0, 0.76, 0.15, 1.0), metallic=0.95, roughness=0.20)
mat_led = create_pbr_material('GreenLED', (0.1, 0.9, 0.4, 1.0), emission=(0.1, 1.0, 0.4, 1.0), emission_strength=5.0)
mat_dark_mesh = create_pbr_material('SpeakerMesh', (0.05, 0.08, 0.12, 1.0), metallic=0.4, roughness=0.7)
mat_silicone = create_pbr_material('SiliconeTip', (0.90, 0.93, 0.96, 1.0), metallic=0.0, roughness=0.45)

# Helper: Create Beveled Rounded Box (Pebble)
def create_pebble(name, scale_vec, location, material):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale_vec
    bpy.ops.object.transform_apply(scale=True)
    
    # Bevel Modifier for organic pebble curve
    bev = obj.modifiers.new(name='Bevel', type='BEVEL')
    bev.width = min(scale_vec) * 0.42
    bev.segments = 8
    bev.limit_method = 'NONE'
    
    # Subsurf for glassy finish
    sub = obj.modifiers.new(name='Subsurf', type='SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return obj

# 2. Main Dock Body
dock = create_pebble('Dock_Body', Vector((0.56, 0.28, 0.38)), Vector((0, -0.06, 0)), mat_porcelain)

# Inner Dock Top Bezel
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.06, 0))
plate = bpy.context.active_object
plate.name = 'Dock_Plate'
plate.scale = (0.46, 0.02, 0.22)
bpy.ops.object.transform_apply(scale=True)
plate.data.materials.append(mat_dock_inner)
bpy.ops.object.shade_smooth()

# Earbud Cradle Recesses & Gold Pins
for side, x in [(-1, -0.12), (1, 0.12)]:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.065, depth=0.045, location=(x, 0.065, -0.01))
    cradle = bpy.context.active_object
    cradle.name = f'Cradle_{side}'
    cradle.data.materials.append(mat_chamber)
    bpy.ops.object.shade_smooth()
    
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.015, location=(x, 0.075, -0.01))
    pin = bpy.context.active_object
    pin.name = f'Pin_{side}'
    pin.data.materials.append(mat_gold)

# 3. Open Top Lid (Angled 68 degrees backwards on hinge pivot)
lid = create_pebble('Lid_Body', Vector((0.56, 0.22, 0.38)), Vector((0, 0.18, 0)), mat_porcelain)
hinge_pivot = Vector((0, 0.08, -0.18))
lid.location.y += 0.02
lid.rotation_euler = Euler((-math.radians(68), 0, 0), 'XYZ')
lid.location = Vector((0, 0.14, -0.12))

# 4. Polished Chrome Hinge Plate
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.05, -0.185))
hinge = bpy.context.active_object
hinge.name = 'Hinge_Plate'
hinge.scale = (0.22, 0.045, 0.018)
bpy.ops.object.transform_apply(scale=True)
hinge.data.materials.append(mat_chrome)
bpy.ops.object.shade_smooth()

# 5. Front Emerald LED Indicator
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.014, location=(0, -0.08, 0.19))
led = bpy.context.active_object
led.name = 'LED_Indicator'
led.data.materials.append(mat_led)
bpy.ops.object.shade_smooth()

# Front Opening Lip Notch
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.055, 0.182))
notch = bpy.context.active_object
notch.name = 'Thumb_Notch'
notch.scale = (0.11, 0.018, 0.015)
bpy.ops.object.transform_apply(scale=True)
notch.data.materials.append(mat_chrome)
bpy.ops.object.shade_smooth()

# 6. Bottom USB-C Port
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.245, 0))
usbc_rim = bpy.context.active_object
usbc_rim.name = 'USBC_Rim'
usbc_rim.scale = (0.11, 0.016, 0.045)
bpy.ops.object.transform_apply(scale=True)
usbc_rim.data.materials.append(mat_chrome)
bpy.ops.object.shade_smooth()

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.246, 0))
usbc_slot = bpy.context.active_object
usbc_slot.name = 'USBC_Slot'
usbc_slot.scale = (0.08, 0.018, 0.026)
bpy.ops.object.transform_apply(scale=True)
usbc_slot.data.materials.append(mat_chamber)

# 7. Left & Right Earbuds Inside Cradles
for side, x in [(-1, -0.12), (1, 0.12)]:
    # Stem
    bpy.ops.mesh.primitive_cylinder_add(radius=0.026, depth=0.24, location=(x, 0.16, -0.01))
    stem = bpy.context.active_object
    stem.name = f'Earbud_Stem_{side}'
    stem.rotation_euler = Euler((0, 0, side * math.radians(6)), 'XYZ')
    stem.data.materials.append(mat_porcelain)
    bpy.ops.object.shade_smooth()
    
    # Chrome Contact Ring on Stem Base
    bpy.ops.mesh.primitive_cylinder_add(radius=0.027, depth=0.035, location=(x, 0.08, -0.01))
    c_ring = bpy.context.active_object
    c_ring.name = f'Earbud_Ring_{side}'
    c_ring.rotation_euler = Euler((0, 0, side * math.radians(6)), 'XYZ')
    c_ring.data.materials.append(mat_chrome)
    bpy.ops.object.shade_smooth()
    
    # Ergonomic Bulb Head
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(x + side * 0.018, 0.26, -0.005))
    head = bpy.context.active_object
    head.name = f'Earbud_Head_{side}'
    head.scale = (1.0, 1.15, 0.95)
    bpy.ops.object.transform_apply(scale=True)
    head.data.materials.append(mat_porcelain)
    bpy.ops.object.shade_smooth()
    
    # Silicone Ear Tip
    bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.038, location=(x - side * 0.022, 0.28, 0.032))
    tip = bpy.context.active_object
    tip.name = f'Earbud_Tip_{side}'
    tip.rotation_euler = Euler((0, 0, -side * math.radians(45)), 'XYZ')
    tip.data.materials.append(mat_silicone)
    bpy.ops.object.shade_smooth()
    
    # Dark Speaker Mesh Grill
    bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.012, location=(x - side * 0.032, 0.29, 0.045))
    grill = bpy.context.active_object
    grill.name = f'Earbud_Grill_{side}'
    grill.rotation_euler = Euler((0, 0, -side * math.radians(45)), 'XYZ')
    grill.data.materials.append(mat_dark_mesh)
    bpy.ops.object.shade_smooth()

print('Earbuds Case Scene created successfully in Blender!')
