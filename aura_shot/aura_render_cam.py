"""Moving camera (../cam_move.py) with camera motion blur. Animated version: renders frames first..last of the arm/head animation, light layers per frame into out_dir/<frame>/.
Diagonal back view (pose_diag) with glowing shoulders, drawn as separate light layers (linear EXR, see-through background).
blender -b ../violet_newhead_eyes.blend --python aura_render_anim.py -- out_dir width samples first-last(of 45 frames at 15 fps) yaw cx,cy,cz height aspect [layers]"""
import bpy, sys, os, math, time
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(a[0]); W = int(a[1]); YAW = float(a[4]); C0 = tuple(float(v) for v in a[5].split(",")); H0 = float(a[6]); ASP = float(a[7]); ONLY = a[8].split(",") if len(a) > 8 else ["key", "soft", "purple"]; s = bpy.context.scene; s.render.engine = 'CYCLES'; cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = 'OPTIX'; cp.refresh_devices(); [setattr(x, 'use', x.type == 'OPTIX') for x in cp.devices]; s.cycles.device = 'GPU'; s.cycles.denoiser = 'OPTIX'; s.cycles.use_denoising = True; s.cycles.samples = int(a[2]); s.render.use_motion_blur = False; s.render.film_transparent = True; s.render.resolution_percentage = 100; s.render.resolution_x, s.render.resolution_y = W, round(W / ASP); s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; s.use_nodes = False
md = bpy.data.objects["V_Hair"].modifiers["Physics"]
for it in md.node_group.interface.items_tree:
    if it.item_type == 'SOCKET' and it.in_out == 'INPUT' and it.name in ("Strand thickness", "Strands kept"): getattr(md.properties.inputs, it.identifier).value = {"Strand thickness": 1.3, "Strands kept": .85}[it.name]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); F0, F1 = (int(x) for x in a[3].split('-')); N15, NF = 45, 72      # 15 fps output: frame i shows the 24 fps animation at 1 + i * 71 / 44
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == 'MESH_CACHE': m.interpolation = 'LINEAR'
for o in bpy.data.collections["Studio"].objects: o.hide_render = True
# the brown paint marks on the back of the jacket would read as holes in this light: lightened here only
for m in {m for m in bpy.data.objects["Jacket"].data.materials if m and m.use_nodes}:
    n_ = m.node_tree
    for b in [x for x in n_.nodes if x.type == 'BSDF_PRINCIPLED' and x.inputs["Base Color"].links]:
        src = b.inputs["Base Color"].links[0].from_socket; N_, L = n_.nodes, n_.links; tc = N_.new("ShaderNodeNewGeometry"); sp = N_.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Position"], sp.inputs[0]); ab = N_.new("ShaderNodeMath"); ab.operation = 'COMPARE'; L.new(sp.outputs[0], ab.inputs[0]); ab.inputs[1].default_value = .0125; ab.inputs[2].default_value = .40; yy = N_.new("ShaderNodeMath"); yy.operation = 'GREATER_THAN'; L.new(sp.outputs[1], yy.inputs[0]); yy.inputs[1].default_value = -.40; mu = N_.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; L.new(ab.outputs[0], mu.inputs[0]); L.new(yy.outputs[0], mu.inputs[1]); bw = N_.new("ShaderNodeRGBToBW"); L.new(src, bw.inputs[0]); lt = N_.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; L.new(bw.outputs[0], lt.inputs[0]); zz = N_.new("ShaderNodeMath"); zz.operation = 'GREATER_THAN'; L.new(sp.outputs[2], zz.inputs[0]); zz.inputs[1].default_value = 1.145; m3 = N_.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; L.new(mu.outputs[0], m3.inputs[0]); L.new(zz.outputs[0], m3.inputs[1]); lt.inputs[1].default_value = .22; m2 = N_.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; L.new(m3.outputs[0], m2.inputs[0]); L.new(lt.outputs[0], m2.inputs[1]); mx = N_.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L.new(m2.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (.46, .49, .56, 1); L.new(mx.outputs[2], b.inputs["Base Color"])
C = Vector(C0); H = H0; cam = bpy.data.objects.new("aura", bpy.data.cameras.new("aura")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; d = Vector((math.sin(math.radians(YAW)), -math.cos(math.radians(YAW)), .06)).normalized(); cam.location = C + d * (H * 85 / 36); cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.dof.use_dof = True; cam.data.dof.focus_distance = H * 85 / 36 - .02; cam.data.dof.aperture_fstop = 5.6
w = bpy.data.worlds.new("aura"); s.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND')
from mathutils import Matrix
PV = Vector((0, -.36, 0)); RT = Matrix.Rotation(math.radians(YAW - 176), 3, "Z"); turn = lambda v: RT @ (Vector(v) - PV) + PV      # lights keep their place relative to the camera
def area(n, loc, aim, size, e, col, rot=True):
    if rot: loc, aim = turn(loc), turn(aim)
    l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new(n, l); o.location = loc; o.rotation_euler = (Vector(loc) - Vector(aim)).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o); o.hide_render = True; o.visible_camera = False; return o
jaw = area("jaw", (-.50, -1.15, 1.50), (-.05, -.42, 1.43), .10, 11, (1, 1, 1)); jc = bpy.data.collections.new("jaw_only"); jc.objects.link(bpy.data.objects["N_Face"]); jaw.light_linking.receiver_collection = jc
hand = area("hand", (-.85, -.62, 1.12), (-.14, -.42, 1.0), .12, 1.5, (1, 1, 1)); noface = bpy.data.collections.new("no_face"); noface.objects.link(bpy.data.objects["N_Face"]); noface.collection_objects[0].light_linking.link_state = "EXCLUDE"      # the overhead lights would burn out her profile
SETS = {"key": ([area("top", (-.10, -.42, 2.45), (.0, -.36, 1.33), .12, 60, (1, 1, 1)), area("top2", (.85, -.50, 2.05), (.05, -.38, 1.36), .12, 22, (1, 1, 1)), area("top3", (-.95, -.42, 2.05), (-.04, -.36, 1.34), .12, 30, (1, 1, 1)), jaw, hand], (0, 0, 0)),
        "soft": ([area("sky", (-.3, 1.4, 2.1), C, 1.8, 9, (1, 1, 1))], (.10, .10, .10)),
        "purple": ([area("pu", (-1.0, -.72, .80), (0, -.36, 1.2), .5, 16, (1, 1, 1)), area("pd", (-.35, -.15, .35), (0, -.36, 1.1), .6, 2.5, (1, 1, 1))], (0, 0, 0))}
for o in SETS["key"][0]:
    if o not in (jaw,): o.light_linking.receiver_collection = noface
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from cam_move import move
from mathutils import Matrix as _M
base = cam.location.copy(); q0 = d.to_track_quat('Z', 'Y'); RX, UY = q0 @ Vector((1, 0, 0)), q0 @ Vector((0, 1, 0)); STEP = (NF - 1) / (N15 - 1); cam.rotation_mode = 'QUATERNION'
def key_camera(fr):      # keys round this frame only, close together, so the blur follows the real speed of the move
    cam.animation_data_clear()
    for j in range(-6, 7):
        i = fr + j / 10; mx, my, ro = move(min(max(i, 0), N15 - 1)); f_ = 1 + i * STEP; cam.location = base + (RX * mx + UY * my) * H; cam.rotation_quaternion = q0 @ _M.Rotation(math.radians(ro), 3, 'Z').to_quaternion(); cam.keyframe_insert("location", frame=f_); cam.keyframe_insert("rotation_quaternion", frame=f_)
    for ly in cam.animation_data.action.layers:
        for st in ly.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5 * STEP; s.render.motion_blur_position = 'END'
for o in bpy.data.objects:
    if o.type != 'CAMERA': o.cycles.use_motion_blur = False      # only the camera blurs: she moves slowly, and this keeps the hair quick to render
for fr in range(F0, F1 + 1):
  sf = 1 + fr * (NF - 1) / (N15 - 1); key_camera(fr); s.frame_set(int(sf), subframe=sf - int(sf))
  if all(os.path.exists(os.path.join(OUT, '%03d' % fr, n + '.exr')) for n in ONLY): continue
  for n, (ls, amb) in [(n, v) for n, v in SETS.items() if n in ONLY]:
    for m, (l2, _) in SETS.items(): [setattr(o, "hide_render", m != n) for o in l2]
    bg.inputs[0].default_value = (*amb, 1); bg.inputs[1].default_value = 1; s.render.filepath = os.path.join(OUT, '%03d' % fr, n + '.exr'); t = time.time(); bpy.ops.render.render(write_still=True); print("A", n, round(time.time() - t, 1), "s", flush=True)
