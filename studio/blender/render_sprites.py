import bpy, json, math, sys, os
import numpy as np
from mathutils import Vector
argv = sys.argv[sys.argv.index("--")+1:]
# 用法：Blender -b --python render_sprites.py -- <模型 .blend/.glb> <風格檔> <材質對應檔> <輸出資料夾> <倍率> [根物件名]
GLB, STYLE, MATMAP, OUT, MULT = argv[0], argv[1], argv[2], argv[3], float(argv[4])
ROOT = argv[5] if len(argv) > 5 else None
STYLED = True
S = json.load(open(STYLE)); MM = json.load(open(MATMAP))
tilt = math.radians(S["camera"]["tilt"]); hb = S["camera"]["heightBoost"]
ppm = S["unitsPerMeter"] * S["exportScale"] * MULT   # exported px per metre
if GLB.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=GLB)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=GLB)
if ROOT: keep = bpy.data.objects[ROOT]
else:
    keep = bpy.data.objects.new("All", None); bpy.context.scene.collection.objects.link(keep)
    for o in list(bpy.data.objects):
        if o.parent is None and o is not keep: o.parent = keep
keepset = set([keep] + list(keep.children_recursive))
for o in list(bpy.data.objects):
    if o not in keepset: bpy.data.objects.remove(o, do_unlink=True)
scene = bpy.context.scene
# bounds, footprint centre
def bounds():
    mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
    bpy.context.view_layer.update()
    for o in keepset:
        if o.type == 'MESH':
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                for i in range(3): mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return mn, mx
mn, mx = bounds()
cx, cy = (mn.x+mx.x)/2, (mn.y+mx.y)/2
root = bpy.data.objects.new("Pivot", None); scene.collection.objects.link(root)
root.location = (cx, cy, 0)
bpy.context.view_layer.update()
keep.parent = root; keep.matrix_parent_inverse = root.matrix_world.inverted()
root.location = (0, 0, 0)
root.scale = (1, 1, hb if STYLED else 1)
r = max(mx.x-mn.x, mx.y-mn.y) / 2 * 1.4143
H = mx.z * (hb if STYLED else 1)
# cell size in metres on screen
cell_w_m = 2*r + 0.3
up_m = H*math.cos(tilt) + r*math.sin(tilt) + 0.15
down_m = r*math.sin(tilt) + 0.15
cell_w = int(math.ceil(cell_w_m*ppm/2)*2); cell_h = int(math.ceil((up_m+down_m)*ppm/2)*2)
pivot = (cell_w/2, up_m*ppm)
# camera: ortho, elevation = tilt, looking from -Y
cam_d = bpy.data.cameras.new("Cam"); cam_d.type = 'ORTHO'
cam = bpy.data.objects.new("Cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
centre_up = (up_m - down_m)/2   # screen-space vertical offset of the cell centre from the pivot
D = 50
view = Vector((0, -math.cos(tilt), math.sin(tilt)))
upv = Vector((0, math.sin(tilt), math.cos(tilt)))
cam.location = view*D + upv*centre_up
cam.rotation_euler = (math.radians(90)-tilt, 0, 0)
cam_d.ortho_scale = max(cell_w, cell_h)/ppm
cam_d.clip_end = 200
R = scene.render
R.engine = 'BLENDER_EEVEE'; R.resolution_x = cell_w; R.resolution_y = cell_h; R.resolution_percentage = 100
R.film_transparent = True; R.use_compositing = False; R.use_sequencer = False; R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'Standard'
try: scene.view_settings.look = 'None'
except Exception: pass
def hexlin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return [x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c]
if STYLED:
    az = math.radians(S["light"]["azimuth"]); el = math.radians(S["light"]["elevation"])
    L = (math.cos(az)*math.cos(el), -math.sin(az)*math.cos(el), math.sin(el))  # Diorama y (to camera) = Blender -Y
    for m in bpy.data.materials:
        if not m.node_tree: continue
        nt = m.node_tree; N = nt.nodes; K = nt.links
        bsdf = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
        out = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
        if not bsdf or not out: continue
        role = MM.get(m.name)
        if role is None: print("UNMAPPED", m.name); role = MM.get("*", next(iter(S["palette"])))
        ramp = S["palette"][role]
        geo = N.new('ShaderNodeNewGeometry')
        un = N.new('ShaderNodeVectorMath'); un.operation = 'MULTIPLY'; un.inputs[1].default_value = (1, 1, hb)
        nr = N.new('ShaderNodeVectorMath'); nr.operation = 'NORMALIZE'
        dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = L
        K.new(geo.outputs['Normal'], un.inputs[0]); K.new(un.outputs['Vector'], nr.inputs[0]); K.new(nr.outputs['Vector'], dt.inputs[0])
        g1 = N.new('ShaderNodeMath'); g1.operation = 'GREATER_THAN'; g1.inputs[1].default_value = S["bands"]["dark"]
        g2 = N.new('ShaderNodeMath'); g2.operation = 'GREATER_THAN'; g2.inputs[1].default_value = S["bands"]["lit"]
        K.new(dt.outputs['Value'], g1.inputs[0]); K.new(dt.outputs['Value'], g2.inputs[0])
        m1 = N.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.inputs['A'].default_value = hexlin(ramp["dark"]) + [1]; m1.inputs['B'].default_value = hexlin(ramp["base"]) + [1]
        m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.inputs['B'].default_value = hexlin(ramp["lit"]) + [1]
        K.new(g1.outputs[0], m1.inputs['Factor']); K.new(g2.outputs[0], m2.inputs['Factor']); K.new(m1.outputs['Result'], m2.inputs['A'])
        em = N.new('ShaderNodeEmission')
        if role in S.get("emissive", []): em.inputs['Color'].default_value = hexlin(ramp["lit"]) + [1]
        else: K.new(m2.outputs['Result'], em.inputs['Color'])
        final = em.outputs[0]
        if role in S.get("translucent", {}):
            tr = N.new('ShaderNodeBsdfTransparent'); mx_ = N.new('ShaderNodeMixShader'); mx_.inputs[0].default_value = S["translucent"][role]
            K.new(tr.outputs[0], mx_.inputs[1]); K.new(em.outputs[0], mx_.inputs[2]); final = mx_.outputs[0]
            try: m.surface_render_method = 'BLENDED'
            except Exception: pass
        K.new(final, out.inputs['Surface'])
    # outlines
    R.use_freestyle = True; R.line_thickness_mode = 'ABSOLUTE'
    fs = bpy.context.view_layer.freestyle_settings
    for ls in list(fs.linesets): fs.linesets.remove(ls)
    px = S["exportScale"] * MULT
    def lineset(name, thick, alpha, **sel):
        ls = fs.linesets.new(name)
        for k in ('select_silhouette','select_border','select_crease','select_contour','select_external_contour','select_material_boundary','select_edge_mark','select_ridge_valley','select_suggestive_contour'):
            if hasattr(ls, k): setattr(ls, k, sel.get(k, False))
        st = ls.linestyle; st.thickness = thick*px; st.color = hexlin(S["ink"]); st.alpha = alpha
        try: st.thickness_position = 'CENTER'
        except Exception: pass
        return ls
    lineset("inner", S["inner"], 0.7, select_silhouette=True, select_border=True, select_crease=True, select_material_boundary=True)
    fs.crease_angle = math.radians(120)
else:
    sun = bpy.data.lights.new("Sun", 'SUN'); sun.energy = 3
    so = bpy.data.objects.new("Sun", sun); scene.collection.objects.link(so); so.rotation_euler = (math.radians(45), 0, math.radians(-50))
    w = bpy.data.worlds.new("W"); scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
names = ["S","SW","W","NW","N","NE","E","SE"]
dirs = names if MULT == 1 else ["S", "SW"]
os.makedirs(OUT, exist_ok=True)
cells = []
for nme in dirs:
    k = names.index(nme)
    root.rotation_euler = (0, 0, -k*math.pi/4)
    R.filepath = os.path.abspath(os.path.join(OUT, f"_{nme}.png"))
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(R.filepath); a = np.array(img.pixels[:], dtype=np.float32).reshape(cell_h, cell_w, 4)
    if STYLED:
        # outer contour: ink in a band of the contour width outside the silhouette (alpha dilation)
        w = S["contour"]*S["exportScale"]*MULT; ri = int(math.ceil(w)); al = a[:, :, 3]; dil = np.zeros_like(al)
        for dy in range(-ri, ri+1):
            for dx in range(-ri, ri+1):
                d = math.hypot(dx, dy)
                if d > w + 0.5: continue
                cov = min(1.0, w + 0.5 - d)
                sh = np.zeros_like(al)
                ys = slice(max(0, dy), cell_h+min(0, dy)); yt = slice(max(0, -dy), cell_h+min(0, -dy))
                xs = slice(max(0, dx), cell_w+min(0, dx)); xt = slice(max(0, -dx), cell_w+min(0, -dx))
                sh[ys, xs] = al[yt, xt]*cov
                dil = np.maximum(dil, sh)
        ink = np.array(hexlin(S["ink"]) , dtype=np.float32)
        ink_srgb = np.array([int(S["ink"].lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)], dtype=np.float32)
        out_a = al + dil*(1-al)
        rgb = (a[:, :, :3]*al[..., None] + ink_srgb*(dil*(1-al))[..., None]) / np.maximum(out_a, 1e-6)[..., None]
        a = np.dstack([rgb, out_a]).astype(np.float32)
    cells.append(a); bpy.data.images.remove(img)
sheet = np.concatenate(cells[::-1], axis=0)   # image rows are bottom-up
si = bpy.data.images.new("sheet", cell_w, cell_h*len(dirs), alpha=True); si.pixels = sheet.ravel().tolist()
si.filepath_raw = os.path.abspath(os.path.join(OUT, "sheet.png")); si.file_format = 'PNG'; si.save()
sc = S["exportScale"]*MULT
frames = {f"{n}_0": {"x": 0, "y": i*cell_h, "width": cell_w, "height": cell_h, "logical": {"x": 0, "y": i*cell_h/sc, "width": cell_w/sc, "height": cell_h/sc}, "direction": n, "frame": 0} for i, n in enumerate(dirs)}
meta = {"mode": "directions", "frameCount": 1, "directions": dirs, "directionFacings": [math.pi/2 + i*math.pi/4 for i in range(len(dirs))],
        "directionOrder": "row 0 faces the camera (S); each next row turns clockwise on screen",
        "pivot": {"x": round(pivot[0]), "y": round(pivot[1]), "logical": {"x": pivot[0]/sc, "y": pivot[1]/sc}},
        "data": {"role": "prop", "source": "3d-render"},
        "frameWidth": cell_w, "frameHeight": cell_h, "fps": 5, "width": cell_w, "height": cell_h*len(dirs), "scale": sc, "format": "png", "image": "sheet.png"}
json.dump({"frames": frames, "meta": meta}, open(os.path.join(OUT, "sheet.json"), "w"), indent=1)
print("DONE", OUT, cell_w, cell_h, len(dirs))
