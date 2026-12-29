---
name: playmason-assets
description: Create or integrate game-ready 2D and 3D assets, high-poly Blender sources, PBR textures, UVs, and optimized exports.
---

# Assets

For Unreal, use `../playmason/unreal.md` and its ue_surface.py importer for local photographed base color, DirectX normal and roughness sets. For terrain blends author the vertex alpha mask and test UVs and seams on the actual mesh. Document source geometry, cooked detail and streamed texture dimensions separately.

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Inspect available project assets and licensing first. Match scale, forward and up axes, UV layout, texel density, naming and material slots to the engine import conventions.
- Keep editable high-detail sources for hero assets. Use suitable LODs, collision and baked detail or a profiled engine geometry pipeline. Use 8K textures only when the brief or visible detail justifies their memory cost.
- Set sprite pivots and filter settings or mesh normals and texture color spaces explicitly. Record licenses and source provenance. Verify missing dependencies before release.
- Reimport the exported asset using the real pipeline and inspect close, medium and far views. Check collision, bounds, memory, shading, seams and scale next to the player.
