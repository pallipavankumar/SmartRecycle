import trimesh
import os

def create_and_save_mesh(shape_type, color, path, size=[1,1,1], height=1, radius=0.5):
    # Ensure directory exists
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    if shape_type == 'box':
        mesh = trimesh.creation.box(extents=size)
    elif shape_type == 'cylinder':
        mesh = trimesh.creation.cylinder(radius=radius, height=height)
    elif shape_type == 'capsule':
        mesh = trimesh.creation.capsule(radius=radius, height=height)
    else:
        mesh = trimesh.creation.icosphere(radius=radius)

    # Set color (RGBA)
    mesh.visual.face_colors = color
    
    # Export as glb
    mesh.export(path, file_type='glb')
    print(f"Generated {path}")

# plastic_bottle: blueish cylinder
create_and_save_mesh('cylinder', [100, 200, 255, 255], 'assets/models/plastic/plastic_bottle.glb', height=2, radius=0.4)

# glass_bottle: greenish cylinder
create_and_save_mesh('cylinder', [50, 200, 100, 255], 'assets/models/glass/glass_bottle.glb', height=2.2, radius=0.35)

# aluminum_can: silver cylinder
create_and_save_mesh('cylinder', [192, 192, 192, 255], 'assets/models/metal/aluminum_can.glb', height=1.2, radius=0.3)

# cardboard_box: brown box
create_and_save_mesh('box', [210, 180, 140, 255], 'assets/models/paper/cardboard_box.glb', size=[2, 2, 2])

# banana_peel: yellow capsule (approximation)
create_and_save_mesh('capsule', [255, 225, 50, 255], 'assets/models/organic/banana_peel.glb', height=1.5, radius=0.2)

# battery: black cylinder
create_and_save_mesh('cylinder', [50, 50, 50, 255], 'assets/models/e_waste/battery.glb', height=0.6, radius=0.15)
