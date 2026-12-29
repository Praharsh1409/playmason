---
name: playmason-ui
description: Build in-game HUDs, menus, inventories, tutorials, and player-facing interaction flows.
---

# UI

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Start with screen states and player intent. Cover first run, pause, settings, failure and return to play. Reuse UI components and game state adapters.
- Keep keyboard and controller focus usable where supported. Preserve selection during dynamic list updates, handle back actions and show progress or actionable errors for loading and saving.
- Verify text scale, long strings, safe areas and layout at target resolutions and aspect ratios. Provide feedback that corresponds to actual gameplay state.
- Run a full menu-to-play-to-restart flow for each supported input. Test empty lists, modal dialogs, localization expansion and interruption during a transition.
