CIRCUIT DE BARCELONA-CATALUNYA — GLB DEVELOPMENT PACKAGE

Included:
- barcelona_render_pipeline.py: Blender 4.x automation script.
- barcelona_preview.png: quick technical top-down preview generated from the supplied GLB (not a final photorealistic render).
- two_panel_composite_scene_of_a_formula_1_race_circ.png: visual concept reference generated for the intended photorealistic look.

Source model:
- Barcelona-Catalunya Grand Prix 2023 layout.
- Source attribution in the embedded GLB metadata: Dave Love / Sketchfab.
- License declared by source metadata: Creative Commons Attribution 4.0 (CC BY 4.0).
- Keep attribution to the original creator and comply with CC BY 4.0 when redistributing derivatives.

What the Blender script does:
- Imports the supplied GLB.
- Preserves existing mesh geometry and imported materials.
- Adds a daylight world, three area lights and nine adjustable cameras.
- Renders nine PNG viewpoints.
- Exports a GLB containing the original scene plus the camera/light rig.

Important limitations:
- This is a render-preparation and scene-rig pass, not a completed architectural reconstruction.
- It does not change the 2023 circuit geometry into a newer layout.
- The nine camera positions are initial framing positions based on the overall model bounds; fine-tune them in Blender for exact garage, pit wall, control tower and paddock close-ups.
- For a final 2026-accurate version, verify the official track plan and update the track-specific geometry and branding separately.

Run (Blender 4.x):
blender --background --python barcelona_render_pipeline.py -- --input "barcelona-catalunya_grand_prix_2023_layout.glb" --output-dir "renders"

The original GLB is not overwritten.
