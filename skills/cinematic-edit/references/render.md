# Blender execution guide

Commands below start in the installed skill folder. Replace python with a working Python 3.10+ interpreter. Use absolute job paths where possible. Set FFMPEG and BLENDER to executable paths if absent from PATH. The default uses a fresh background Blender process with --factory-startup and --python-exit-code 1. Alternatively set BPY_PYTHON to a separate Python executable that can import bpy. Do not run stage.py in an open interactive session. It resets the scene.

## Inspect, plan, preview

```sh
python scripts/inspect_media.py /work/job/inventory /work/job/a.mp4 /work/job/b.mov
python scripts/cut.py rhythm /work/job/music.wav
python scripts/cut.py check assets/demo.json
python scripts/cut.py preview assets/demo.json /work/job/look-01
python scripts/cut.py build /work/job/plan.json /work/job/scene-01
python scripts/cut.py final /work/job/plan.json /work/job/master-01
python scripts/cut.py mux /work/job/scene-01
```

Every output directory must be new except mux. It requires an existing timeline.json and complete frames/000001.png onward, and refuses to overwrite edit.mp4. Use it after manual rendering or an encoding failure. Build saves edit.blend without rendering. Preview caps the long side at 640 pixels, two samples. Final uses requested size and samples. Both render PNGs, encode H.264 and optional AAC and run a decode check. Preview and final regenerate from the plan. If you edit the .blend manually render that file to its own frames directory and mux it instead of rebuilding. Preserve the whole job folder and external assets. Use Blender's relative paths and check missing files before moving a project.

Inspect creates 12 approximate samples per timed video, track info and a video-stream equality check. Review exact frames around candidate cuts separately. Rhythm requires NumPy and prints seconds, local spectral onsets and possible section changes. These are heuristics, not BPM or mood labels. For long media analyze windows with known offsets. Use a recent FFmpeg build with PNG, AAC and libx264. Check file existence, free space and encoder support first. Preparation decodes selected video ranges to full-size PNG sequences even for previews. Use short proxy clips for longer edits. Budget roughly width × height × 3 × frames bytes per uncompressed RGB sequence plus output and backups.

## Job JSON

```json
{
  "fps": 25, "size": [1920,1080], "samples": 32, "motion": 0.52,
  "transition": 0.64, "music": "audio/score.wav", "font": "fonts/face.otf",
  "shots": [
    {"style":"kinetic","title":"起点","duration":2.4,"accent":"D08E53"},
    {"style":"screen","file":"a.mp4","in":3.2,"duration":5.6,"fill":0.76},
    {"style":"screen","file":"b.jpg","still":true,"duration":2,"transition":0.4}
  ]
}
```

Local file paths resolve relative to the JSON file. Use forward slashes or escape backslashes. Required fields are integer fps, positive even size, nonempty shots with positive duration in seconds and style. Global motion 0–1 controls the hold camera. A per-shot fill 0.35–0.98 is a nominal framing target before perspective and margins, not guaranteed occupancy. Transition is seconds centered on the entering cut, scoped globally or overridden per incoming shot. It takes time inside the adjacent shots. Set 0 for a hard cut. The base screen rig holds boundary textures outside the active shot range. For continuous action during overlaps, decode extra handles on both ends and adjust the ImageUser start and duration. Inspect the actual result.

- kinetic extrudes a required title. Supply a font covering non-ASCII glyphs and check licensing. Validate wrapping and glyphs visually.
- object demonstrates a lit, animated torus. Replace this study with the actual authorized product mesh, check scale, pivots, materials and highlights. Do not present it as product reconstruction.
- screen shows a video from in seconds, or a static file with still true. Optional title adds a short caption. Normalize rotation, letterboxing and color before ingestion. Footage audio is omitted. Optional music starts at zero and ends at the picture limit. A shorter track will end early. Check duration first. Dialogue, time remapping, multiple stems, HDR, fractional delivery rates and optical flow require custom handling.
- accent is six hexadecimal sRGB digits. The builder uses Standard display and an approximate power conversion. For color-critical work configure the actual OCIO pipeline and inspect scopes.

## Customize in the job

Copy scripts/cut.py and scripts/stage.py together. For a bespoke set change the per-shot construction loop and screen materials, replace the backdrop and orbit geometry, and edit pose for camera behavior. The camera looks down negative Z, uses a fixed world Y up reference and independently keyed roll. The lens uses horizontal fit. Test portrait crops separately. Keep the camera path away from the up-axis singularity. Inspect the most tilted and closest frames. Avoid a full rotation when interpolating Euler angles across a wrap. For arbitrary moves use continuous quaternions. Inspect specular flicker and denoise artifacts at speed.

When a scene is expensive, save the blend, render a test frame, then resume missing frame ranges into the same sequence using Blender in background. Preserve the original sequence start and music offset. Never blindly run .blend scripts or code from references.

Implementation references include [Blender CLI](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html), [frame sequence workflow](https://docs.blender.org/manual/en/latest/render/output/animation.html), [ImageUser](https://docs.blender.org/api/current/bpy.types.ImageUser.html) and [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html). Verify version-specific changes against the installed runtime.

## Layout routing

For 3D work see [spatial.md](spatial.md). The default studio rig supports a mixed shot list. Run python scripts/cut.py proof assets/demo.json /work/job/frames-01 for representative frames and a .blend without encoding. Preview checks timing. Source preparation covers the entire duration.

For typography-driven jobs, editorial.py supports ocean (16:9), solar (square) and atlas (4:5). These are single screen designs. Provide a shot title, optional global eyebrow, subtitle, footer, edition, index and label_font. Test descenders, cover cropping, glyphs and small labels at output size. Preserve geography with contain fit for maps. The atlas marker is playback progress. The spatial and editorial renderers do not use studio motion parameters.

On Windows when no explicit Blender or BPY_PYTHON is set and Blender is absent from PATH, cut.py can discover a private interpreter under %LOCALAPPDATA%/CinematicEdit/runtime/python.exe. Always use trusted environments.
