"""Fast motion preview: plain shading, no light passes. blender -b violet_turn.blend --python quick_preview.py -- out_dir width [first-last]"""
import bpy, sys, os, math, time, numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cam_move import move, N
a = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(a[0]); os.makedirs(OUT, exist_ok=True); W = int(a[1]); H_ = round(W * 816 / 1920 / 2) * 2; A0, A1 = (int(x) for x in a[2].split("-")) if len(a) > 2 else (0, N - 1); s = bpy.context.scene; t0 = time.time()
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == 'MESH_CACHE': m.interpolation = 'LINEAR'
    n = o.name; o.color = (.62, .62, .72, 1)
    if n.startswith(("V_Hair", "V_Braid", "V_Cap", "V_Brow", "N_Brow")): o.color = (.80, .66, .42, 1)
    elif n.startswith("V_Ribbon"): o.color = (.50, .03, .06, 1)
    elif n == "V_Waistband": o.color = (.16, .08, .07, 1)
    elif n.startswith(("N_Face", "N_Ear", "N_Lid")): o.color = (.86, .66, .58, 1)
    elif n == "V_Skirt": o.color = (.46, .42, .54, 1)
for o in bpy.data.collections["Studio"].objects: o.hide_render = True
md = bpy.data.objects["V_Hair"].modifiers["Physics"]
for it in md.node_group.interface.items_tree:
    if it.item_type == 'SOCKET' and it.in_out == 'INPUT' and it.name in ("Strand thickness", "Strands kept"): getattr(md.properties.inputs, it.identifier).value = {"Strand thickness": 2.2, "Strands kept": .4}[it.name]
s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_shadows = False; sh.show_cavity = True; s.display.render_aa = '8'; s.render.film_transparent = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H_, 100; s.render.use_motion_blur = False
C = Vector((.005, -.36, 1.245)); H = .575; y = math.radians(238); d = Vector((math.sin(y), -math.cos(y), .06)).normalized(); q = d.to_track_quat('Z', 'Y'); R, U = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); cam = bpy.data.objects.new("mv", bpy.data.cameras.new("mv")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; base = C + d * (H * 85 / 36)
g = np.random.default_rng(3); D = np.stack([g.uniform(-3, 3.2, 900), g.uniform(-1.6, .9, 900), g.random(900)], 1); yy, xx = np.mgrid[0:H_, 0:W]; px, py = (xx + .5 - W / 2) / H_, -(yy + .5 - H_ / 2) / H_; tmp = os.path.join(OUT, "_t.png")
def look(i):      # one picture at output time i, the character held at the current pose
    u, v, r = move(i); cam.location = base + (R * u + U * v) * H; cam.rotation_euler = (q @ Matrix.Rotation(math.radians(r), 3, 'Z').to_quaternion()).to_euler(); s.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); p = np.array(im.pixels[:], np.float32).reshape(H_, W, 4)[::-1]; bpy.data.images.remove(im)
    X, Y = px + u, py + v; hz = np.clip((-Y + .25 * X + .35) / 1.5, 0, 1)[..., None] ** 1.6; bg = np.array([.045, .04, .06]) + hz * np.array([.17, .08, .36])
    f = i / 15; X_, Y_ = D[:, 0] - .015 * f - u, D[:, 1] - .05 * f - v; cx, cy = ((X_ * H_) + W / 2).astype(int), ((-Y_ * H_) + H_ / 2).astype(int); ok = (cx > 0) & (cx < W - 1) & (cy > 0) & (cy < H_ - 1)
    for k in np.nonzero(ok)[0]: b = .25 + .65 * D[k, 2]; bg[cy[k], cx[k]] += b; bg[cy[k], cx[k] + 1] += b * .5; bg[cy[k] + 1, cx[k]] += b * .5
    return np.clip(bg, 0, 1) * (1 - p[..., 3:]) + p[..., :3] * p[..., 3:]
for i in range(A0, A1 + 1):
    sf = 1 + i * 71 / 44; s.frame_set(int(sf), subframe=sf - int(sf)); a_, b_ = move(i - .5), move(i); px_ = math.hypot(a_[0] - b_[0], a_[1] - b_[1]) * H_; n = int(np.clip(px_ / 4, 1, 60)); im = sum(look(min(max(i - .5 * (1 - (k + 1) / n), 0), N - 1)) for k in range(n)) / n
    o = bpy.data.images.new("o", W, H_); o.pixels.foreach_set(np.dstack([im, np.ones((H_, W))])[::-1].astype(np.float32).ravel()); o.filepath_raw = os.path.join(OUT, "%03d.png" % i); o.file_format = 'PNG'; o.save(); bpy.data.images.remove(o)
os.path.exists(tmp) and os.remove(tmp); print("QP done", round(time.time() - t0), "s")
