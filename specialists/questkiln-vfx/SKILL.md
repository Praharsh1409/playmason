---
name: questkiln-vfx
description: Build in-game particles, trails, impacts, weather effects and readable visual feedback.
---

# VFX

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Tie effects to gameplay events and define when they start, end or cancel. Use scale, timing and contrast to signal importance. Keep warnings visible during combat, motion and camera shake.
- Choose sprites, meshes, shaders or GPU particles based on platform and behavior. Set bounds, lifetime, maximum instances and quality tiers. Reuse or pool resources where profiling warrants it.
- Check transparency overdraw and emissive intensity in dense scenes. Provide reduced flash or motion options when required and coordinate distinct hazards with sound or text.
- Trigger the effect repeatedly, interrupt it halfway and test simultaneous effects on the actual renderer. Capture the result and record measured frame cost where available.
