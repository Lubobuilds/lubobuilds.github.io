---
name: find-3d-models
description: Finds a ready 3D model in NVIDIA's free SimReady library, downloads only what I picked and makes a small GLB file for a browser game. Use when I need a real object in a 3D scene or game and do not want to build it from code.
---

# Find a ready 3D model

The library is `nvidia/simready-assets` on Hugging Face: 3,285 models on 30 December 2026. It has tools, car parts, food, furniture, boxes, forklifts and medical equipment. It has no characters, animals or trees.

1. **Ask what the object is for** if I did not say: close to the camera or far away, browser or Blender.
2. **Save the two scripts below** next to the project.
3. **Search** with one or two plain words: `python find_model.py search office chair`. Names use words like `powerTool_drill_a01`, so try a second word if nothing matches.
4. **Show me up to three matches with their size** and say which one you would take. Wait for my answer if it is over 200 MB. Never download the whole library.
5. **Download:** `python find_model.py get NAME models`. Several names at once also work: `get NAME1 NAME2 models`.
6. **Convert for the browser:** `blender -b --factory-startup -P usd_to_glb.py -- MAIN_FILE.usd NAME.glb 60000`. Use fewer triangles for small or distant objects.
7. **Open the result and look at it.** Check shape, colors and size next to something else in the scene. Sizes are in meters.
8. **Give credit.** The license is CC BY 4.0. It allows commercial use if you name the author. Add to the credits: `3D models: NVIDIA SimReady Assets, CC BY 4.0, changed`. Read the `LICENSE.txt` that comes with the model too.

If nothing fits, say so. Do not pass off a different object as the one I asked for.

## find_model.py

```python
"""Find and download a few models from NVIDIA SimReady Assets (CC BY 4.0). No packages needed.
python find_model.py search office chair
python find_model.py get food_produce_apple_b01 powerTool_drill_a01 models
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

REPO = 'nvidia/simready-assets'
API = f'https://huggingface.co/api/datasets/{REPO}/tree/main'

def pages(url):
    out = []
    while url:
        req = urllib.request.Request(url, headers={'User-Agent': 'find-model'})
        with urllib.request.urlopen(req, timeout=60) as r:
            out += json.load(r)
            m = re.search(r'<([^>]+)>; rel="next"', r.headers.get('Link') or '')
        url = m and m[1]
    return out

def files(name):
    if not re.fullmatch(r'[\w.-]+', name):
        sys.exit('Bad model name')
    L = pages(f'{API}/{name}?recursive=true&limit=1000')
    return [x for x in L if x['type'] == 'file' and '/source_assets/' not in x['path']]

def search(words):
    names = [x['path'] for x in pages(API + '?limit=1000') if x['type'] == 'directory']
    hit = [n for n in names if all(w.lower() in n.lower() for w in words)]
    print(len(hit), 'of', len(names), 'models match')
    for n in hit[:15]:
        print(f'{n}  {sum(x["size"] for x in files(n)) / 1e6:.1f} MB')

def fetch(job):
    path, size, p = job
    if os.path.exists(p) and os.path.getsize(p) == size:
        return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    url = f'https://huggingface.co/datasets/{REPO}/resolve/main/' + urllib.parse.quote(path)
    for left in (2, 1, 0):
        try:
            urllib.request.urlretrieve(url, p)
            return
        except OSError:
            if not left:
                raise
            time.sleep(2)

def get(names, folder):
    root, jobs, start = os.path.abspath(folder), [], time.time()
    for name in names:
        for x in files(name):
            p = os.path.abspath(os.path.join(root, x['path']))
            if not p.startswith(root + os.sep):
                sys.exit('Unexpected path: ' + x['path'])
            jobs.append((x['path'], x['size'], p))
    with ThreadPoolExecutor(12) as pool:
        list(pool.map(fetch, jobs))
    for path, _, p in jobs:
        if re.fullmatch(r'[^/]+/simready_usd/sm_[^/]+\.usd', path):
            print('main file:', p)
    print(f'{len(names)} models, {sum(j[1] for j in jobs) / 1e6:.0f} MB, {time.time() - start:.0f} s')

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) > 1 and a[0] == 'search': search(a[1:])
    elif len(a) > 2 and a[0] == 'get': get(a[1:-1], a[-1])
    else: print(__doc__)
```

## usd_to_glb.py

```python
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
```
