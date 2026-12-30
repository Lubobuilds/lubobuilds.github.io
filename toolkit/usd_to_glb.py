"""Turn a USD model into one small GLB for the browser. Needs Blender 3.5 or newer.
blender -b --factory-startup -P usd_to_glb.py -- model.usd model.glb 60000
The last number is the most triangles you want. Textures are cut to 1024 pixels."""
import bpy, os, sys

src, dst, limit = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.usd_import(filepath=os.path.abspath(src))
mesh = [o for o in bpy.data.objects if o.type == 'MESH']
for o in mesh:
    o.data.calc_loop_triangles()

def untile(o):
    """GLB has no tiled (UDIM) textures: give every tile its own material."""
    if o.data.users > 1:
        o.data = o.data.copy()
    d, made = o.data, {}
    uv = d.uv_layers.active
    if not uv:
        return
    tiled = lambda m: m and m.use_nodes and any(n.type == 'TEX_IMAGE' and n.image and n.image.source == 'TILED' for n in m.node_tree.nodes)
    base = list(d.materials)
    for f in d.polygons:
        m = base[f.material_index] if f.material_index < len(base) else None
        if not tiled(m):
            continue
        n = len(f.loop_indices)
        tu = int(sum(uv.data[i].uv.x for i in f.loop_indices) / n // 1)
        tv = int(sum(uv.data[i].uv.y for i in f.loop_indices) / n // 1)
        key = f.material_index, tu, tv
        if key not in made:
            c = m.copy()
            for t in c.node_tree.nodes:
                if t.type == 'TEX_IMAGE' and t.image and t.image.source == 'TILED':
                    path = bpy.path.abspath(t.image.filepath).replace('<UDIM>', str(1001 + tu + 10 * tv))
                    color = 'sRGB' if any(l.to_socket.name == 'Base Color' for out in t.outputs for l in out.links) else 'Non-Color'
                    t.image = bpy.data.images.load(path, check_existing=True)
                    t.image.colorspace_settings.name = color
            d.materials.append(c)
            made[key] = len(d.materials) - 1
        for i in f.loop_indices:
            uv.data[i].uv.x -= tu
            uv.data[i].uv.y -= tv
        f.material_index = made[key]

for o in mesh:
    untile(o)
before = sum(len(o.data.loop_triangles) for o in mesh)
share = min(1, int(limit) / max(1, before))
for o in mesh:
    if share < 1:
        o.modifiers.new('less', 'DECIMATE').ratio = share
for i in bpy.data.images:
    if i.source == 'FILE' and max(i.size) > 1024:
        k = 1024 / max(i.size)
        i.scale(max(1, int(i.size[0] * k)), max(1, int(i.size[1] * k)))
bpy.ops.export_scene.gltf(filepath=os.path.abspath(dst), export_format='GLB', export_apply=True, export_image_format='JPEG')
print('triangles before:', before, 'target:', limit, 'file MB:', round(os.path.getsize(dst) / 1e6, 1))
