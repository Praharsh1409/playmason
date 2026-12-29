---
name: playmason-world
description: Create open-world layouts, terrain, biomes, roads, regions and streaming boundaries.
---

# World

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

For streaming, fill the world budget described in the installed sibling `../playmason/pipeline.md`. Run the plan command before expansion and recheck against full-speed crossing measurements.

- Translate traversal speed and travel time into route length. Size regions around landmarks, encounters and the intended quiet intervals. Specify vertical travel and access gates.
- Build two adjacent regions around a real transition first. Use engine-native streaming, terrain and LOD tools when supported. Keep saved entity IDs and quest state stable across loading or unloading.
- Reuse installed, suitable terrain assets. Save procedural seeds and author exceptions for important routes, landmarks and settlements. Check seams, navigation and distant silhouettes.
- Traverse a boundary at maximum supported speed, backtrack and load near it. Record frame hitches, memory or loading time if measurable, then apply the budget to expansion.
