# v11 work in progress (not final), 12:32 PT Dec 20 2026

## Priority 1: Godot hand close-ups
White nails: FIXED. The nail material has no base colour; the nail colour is stored in COLOR_0 vertex colours, and Godot imports them with vertex_color_use_as_albedo=false, so nails render white. Fix: meshes/*_v11_nailfix.glb bake the mean nail vertex colour (linear 0.424, 0.206, 0.111) into baseColorFactor and drop COLOR_0. No engine/runtime change needed.

Faceting: NOT a Godot import problem. Ruled out: compression, LOD, lost normals (Godot normals == GLB normals, smooth and continuous), normal map, shadows, MSAA, SSS, blend shapes (all 0). The GLB base positions match the .blend exactly. Rendering the .blend itself in Blender from the same Godot camera with a hard sun shows the same facets (compare/jules_hand1_blend_mat.png). With the soft 3-area-light rig used by the Blender pose previews, the same pose looks smooth (compare/jules_hand1_blend_soft.png). Cause: the verify scene's hard directional key light exaggerates the shading on the triangulated hand mesh.
Test: godot_after_nailfix_softlight/ uses vr_soft.gd (3 large soft omni lights instead of the directional 3-point rig). Hands look smooth, close to Blender. This is a lighting change in the verify scene only. It is not in the game, and the game's own lighting decides what players see.
Rejected mesh fixes: rejected/subdiv (spikes, torn nails), rejected/smooth (collapsed fingers, wrist hole).

Folders: godot_before = v10 Godot verify; godot_after_nailfix = nail fix, original lighting; godot_after_nailfix_softlight = nail fix + soft rig.

## Priority 2: not started.
## Latent issue: every facial shape key on the body mesh also moves hand vertices (identical offset in all 38 keys, up to 10.3 mm Jules / 9.6 mm Mara). Weights are 0 and no clip animates them, so nothing shows now, but enabling facial expressions would deform the hands.
