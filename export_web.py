"""Export the saved scene to glTF for the standalone web viewer.
Run with: blender -b shaxian_store.blend --python export_web.py
"""
import bpy
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "web", "shaxian.glb")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# Keep the scene as-is; export only renderable geometry.
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.select_set(True)

bpy.ops.export_scene.gltf(
    filepath=OUT,
    export_format='GLB',
    use_selection=True,
    export_apply=True,
    export_yup=True,
    export_materials='EXPORT',
    export_cameras=False,
    export_lights=False,
    export_extras=True,
    export_texcoords=False,
    export_normals=True,
)
print("EXPORTED:", OUT, os.path.getsize(OUT))
