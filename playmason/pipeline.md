# Local production commands

Use Python 3.9+ with the pipeline.py beside this file. Commands below assume a Codex install in the project root. For Claude Code replace .agents with .claude. In the source checkout use playmason/pipeline.py.

## Shared plan

Use a project-root playmason.plan.json. List tasks in execution order. Each output has exactly one owner. A later task can consume an earlier named output. When changing an artifact in stages, give each version its own name.

~~~json
{
  "milestones": [
    {
      "name": "First encounter",
      "work": [
        {"owner": "combat", "reads": [], "writes": ["confirmed hit"]},
        {"owner": "vfx", "reads": ["confirmed hit"], "writes": ["impact burst"]},
        {"owner": "audio", "reads": ["confirmed hit"], "writes": ["impact cue"]}
      ],
      "check": "Strike once and confirm one burst and one cue. Miss and confirm silence."
    }
  ]
}
~~~

Validate with `python .agents/skills/playmason/pipeline.py plan playmason.plan.json`. Specialist names use their catalog suffix. Include the handoffs in the approved brief. The plan command checks dependencies and budgets. The coding agent implements each task and verifies its effects.

## World and frame budgets

For streamed worlds add a top-level world object. The following example models two active regions and sixteen resident compressed maps, with room for engine overhead outside the asset budget.

~~~json
{
  "route_m": 1800, "speed_mps": 12, "load_ms": 400, "margin_m": 8,
  "preload_m": 20, "resident_cells": 2, "mesh_mib_per_cell": 48,
  "textures": [{"count": 16, "width": 2048, "height": 2048, "bits_per_pixel": 8, "mips": true}],
  "memory_mib": 256
}
~~~

Use the measured compressed format per texture group. The estimate adds one third for full mip chains and counts shared textures once. Keep editable high-poly models and offline 8K renders out of the runtime estimate. Measure the busiest boundary at maximum speed with unloading, return and save/load. Revisit actual memory, stutter, and the product of travel speed and worst cell load time plus margin.

## Tools

Set GODOT, BLENDER or UNREAL_EDITOR to the relevant executable path, or use --godot, --blender or --editor. From the game root, invoke the installed pipeline.py with the following arguments.

| Arguments | Operation |
| --- | --- |
| `art art/build.py assets` | Run a trusted project script in background Blender with the output folder after the double dash. |
| `import .` | Import resources into Godot and check engine errors. |
| `run .` | Launch the current Godot scene configured as the main scene. |
| `export . ../build/Game.exe --preset "Windows Desktop"` | Export using a matching installed Godot template and a project preset. |
| `route playmason.plan.json ../build/Game.exe ../reports` | Exercise a compatible exported build and check fresh evidence. |
| `unreal Ridge.uproject` | Launch the Unreal project in game mode. |
| `unreal Ridge.uproject --test System.Core.Containers.Smoke` | Run an Unreal automation test headlessly and check its JSON results. Use a project test name for gameplay. |

## Route contract

The route command expects a Godot build with a project-specific input driver. Use the reference [driver](https://github.com/Praharsh1409/playmason/blob/main/examples/last-light/route.gd) as a starting point. Enable it only when a dedicated test directory follows `-- --route`. Send the same inputs players use, assert intermediate state, use an isolated save and exit with a nonzero code on failure.

Add a checks object to the plan with ordered events, captures (PNG stems) and fps. Optional fields are resolution as [width, height], video_mib, and min_crossings with max_seam_ms. See [the complete plan](https://github.com/Praharsh1409/playmason/blob/main/examples/last-light.plan.json).

Write result.json in the test directory with events, renderer (a window backend), frame_count, p95_ms and resolution. Save real PNGs for each capture. For the corresponding budgets include video_bytes, crossings, seam_peak_ms, worst_cell_ms and peak_forward_mps. Include hardware, run time, median and maximum frame time for comparison. The runner checks the engine log, route, dimensions and targets. Inspect actual images, input feel and audio separately and document unverified checks.
