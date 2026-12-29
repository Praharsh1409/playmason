---
name: questkiln-progression
description: Implement game economy, inventories, loot, crafting, leveling, unlocks, and reward balance.
---

# Progression

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Specify sources, sinks, prices, limits, unlock timing and how rewards support the core loop. Use data for tuning and stable IDs for save compatibility.
- Treat exchanges as a single state transition so retrying a reward or canceling a shop interaction cannot duplicate items or lose currency. Define full-inventory behavior.
- Simulate sample progressions with expected, low and high rewards. Check whether an unlucky player can still progress and whether a repeatable source overwhelms other choices.
- Test the purchase or reward through UI, with insufficient resources, a full inventory, reload and repeated input.
