# Violet Evergarden edit

A 3-second shot of Violet turning her head: 45 frames, 1920x816, 15 fps. Made in Blender 5.3.

**Finished video:** `violet_turn_final.mp4`

## What's here

| Path | What it is |
| --- | --- |
| `violet_turn.blend` | The scene: Violet, hair, clothes, rig and animation |
| `cache/` | Baked movement for hair, jacket and skirt, plus face textures |
| `source/` | Clothing textures |
| `cam_move.py` | The camera move |
| `quick_preview.py` | Fast preview without the lighting |
| `aura_shot/` | Render, glow and snow, and video export scripts |
| `credits/` | Where the original models came from |

Keep the folders next to the `.blend`, or textures and movement will go missing.

## Getting it

The big files use Git LFS. Install it, run `git lfs install`, then clone. "Download ZIP" may not include them.

## Rendering

The final camera move, lights, glow and snow are added by the scripts, so rendering straight from Blender won't look like the video. In Git Bash:

```bash
BLENDER="/path/to/blender.exe" ./aura_shot/render_cam.sh
```

This takes about an hour on an RTX 5070 Laptop and writes `violet_turn_render.mp4`.

## Credits

Based on two Sketchfab models. Check their license terms before sharing this publicly.

- [3D Fanart](http://sketchfab.com/3d-models/3d-fanart-violet-evergarden-0ad8c5f5c630412eb4d240d5d46a1295) by AllanMitsuse (body and clothes)
- [Violet Evergarden](http://sketchfab.com/3d-models/violet-evergarden-4d4e018ee4c842a78d445c8ebbde9730) by ItzelMartinez (head)
