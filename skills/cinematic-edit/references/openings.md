# Directing a handoff into real footage

Work backwards from the first action the audience should see. Use these steps for a title opening, chapter transition or trailer that introduces footage.

## Select the shot

1. Inspect supplied clips first. Separate inspiration from publishable material. When sourcing is in scope, research both professional sequences and primary footage. For science and nature, check mission archives, expedition pages or licensed libraries. Give individual credits for the footage and any stills. Avoid promotional logos, third-party inserts and uncleared music. Keep an existing source bug intact.
2. Watch the downloaded file. Note resolution, frame rate, whether time is compressed, source in/out and extra handles. Inspect neighboring frames and sample subject positions in normalized coordinates. Repeat after trimming, rotation or speed changes. Log crop, source link, credit, rights, duration and any retiming.
3. Select a shared feature such as a bright edge, silhouette, trajectory or texture. Mark what is simulated. For scientific material, report false color or artistic depth and avoid implying a measured value or natural speed.

## Direct the transition

- **Establish.** Open in motion. Use foreground occlusion and real geometry with light grazing a bevel, grain or surface detail. Place the title against quiet luminance and check it at phone size. Give the viewer enough time to read a full phrase.
- **Cross.** On a musical accent accelerate the camera or foreground layer. Align the real moving subject before the graphic leaves. Project video through an aperture, pass an object in front of it, or match a rendered feature to the source. Let both layers move together briefly. Use a tracked mask or 3D camera solve when necessary. Check for jumps between takes.
- **Land.** Ease the camera. Carry an optical flare, drifting particles or highlight into the real shot and let it decay. Keep the source movement visible. A teaser can end once the first action reads. In longer edits maintain consistent subject scale with gentle parallax in quiet sections, reserving faster motion for cuts.
- **Sound.** Preserve locked timing and audio in private edits. For public examples verify separate audio rights. Use a cleared recording or an authorized new soundtrack. Keep a silent version when unavailable. Do not assume embedded audio is cleared.

## Prove the programme works

Choose a passage whose original context supports the edit. A source clip alone is insufficient if the viewer cannot tell what is happening. Document the observation, source time, intended edit and the first meaningful payoff. If deleting the opener removes the entire idea, revise the body first. For explanatory material distinguish recorded observations from models. For documentary footage keep the dates, dives or locations honest. For sports use the real order and show the decisive action. For tribute pieces protect the subject’s original motion.

See [editable shot lists](../scripts/openings/story.json), [episode runner](../scripts/openings/episode.py) and [revision checks](revisions.md). After every feedback turn update the job record. When a brief asks to refine an older design, recover that geometry and motion before changing look development.

## Build and inspect

The [reference implementation](../scripts/openings/rebuild.py) contains three specific shot studies. The source manifest verifies those exact files. Copy scripts to the job and refit source time, orientation, tracking, fonts and lighting when changing subjects. For a fully native Blender deliverable put footage, camera motion and masks into the scene and compositor. These examples use Cycles for models and type and an external animated compositor.

Check first motion, readable title, peak velocity, overlap, first clean shot and last action at full resolution. Compare full-speed playback with sampled frames. Inspect for clipping, black seams around alpha, texture shimmer, uniform procedural surfaces and accidental disclosures. Use temporal sampling for fast CG and distinct texture scales for close-ups. Decode the delivered file with sound. Disclose upscaling, retiming and differences between the native scene and final composite.
