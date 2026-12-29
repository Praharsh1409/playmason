---
name: playmason-input
description: Implement and test device bindings, controller support, touch input, remapping, and action contexts.
---

# Input

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Model actions independently of devices and set contexts for play, menus, vehicles or editing. Define how they switch and when an action is consumed.
- Keep rebinding and prompts in sync. Set dead zones, hold or toggle behavior and input buffering where meaningful. Handle reserved bindings and duplicate assignments explicitly.
- Apply consistent focus navigation. Recover from disconnected devices, window focus loss and a held action across context changes.
- Test defaults, rebind, conflicting bindings, controller hot-plug and save/reload, using the actual devices available.
