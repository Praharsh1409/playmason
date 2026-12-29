---
name: playmason-graphics
description: Create a game's visual direction and implement in-engine lighting, shaders, rendering and post-processing.
---

# Graphics

For Unreal, use `../playmason/unreal.md` to compare reference shots under matched exposure. Inspect the highest resident mip at the intended camera distance and test shadow stability in motion.

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Agree on a reference shot and visual rules for scale, color, composition, exposure and material response. Make visual concepts when useful and distinguish them from engine screenshots.
- Light a representative scene in the target renderer. Check silhouettes, roughness, shadows, atmosphere and legibility while moving. Apply post-processing after the scene reads on its own.
- Profile expensive lights, shadows, transparency and shaders on supported hardware. Verify fallbacks for lower graphics settings when in scope. Keep source asset detail, texture size and render resolution separate.
- Compare real gameplay captures before and after. Inspect shadow stability, exposure jumps, readability and frame cost on the same route.
