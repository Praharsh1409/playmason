---
name: playmason-playtest
description: Run game smoke tests, verify player journeys, reproduce regressions and collect playable-build evidence.
---

# Playtest

For Unreal, follow `../playmason/unreal.md` to instrument the route and run unreal_quality.py on an extracted build. Compare the resulting images with the brief and check the worst frame alongside the percentile.

For a packaged Godot game, use the route contract in the installed sibling `../playmason/pipeline.md`. Implement the input driver for the project's own player journey and run the route command against the exported artifact. Review its captures and log before reporting success.

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Turn design acceptance criteria into reproducible player flows with an entry point, inputs, expected results and relevant state.
- Launch the game or a real packaged build. Test the changed path, a failure, recovery, and a repeated action or reload. Gather screenshots, clips or logs where possible.
- Report reproducible failures with steps, expected and actual results. Fix and rerun in the same build conditions when the user requested implementation.
- State platform, build and tests actually run. Keep headless checks and visual or input checks distinct when a renderer or device is unavailable.
