"""frames/####.png -> mp4 at 15 fps. blender -b --factory-startup --python encode.py -- frames_dir out.mp4"""
import bpy, sys, os, glob
a = sys.argv[sys.argv.index("--") + 1:]; F = sorted(glob.glob(os.path.join(os.path.abspath(a[0]), "*.png"))); s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 816, 100; s.render.fps = 15; s.frame_start, s.frame_end = 1, len(F)
se = s.sequence_editor_create(); st = (se.strips if hasattr(se, "strips") else se.sequences).new_image("f", F[0], 1, 1)
for f in F[1:]: st.elements.append(os.path.basename(f))
s.render.image_settings.media_type = 'VIDEO' if hasattr(s.render.image_settings, "media_type") else None
s.render.image_settings.file_format = 'FFMPEG'; s.render.ffmpeg.format = 'MPEG4'; s.render.ffmpeg.codec = 'H264'; s.render.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'; s.render.ffmpeg.ffmpeg_preset = 'GOOD'
s.view_settings.view_transform = 'Standard'; s.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(animation=True); print("ENC done", len(F))
