# Last Light • Echo Ridge

[Download the Windows x64 game](https://github.com/Praharsh1409/playmason/releases/download/last-light-v1/LastLight-Windows-x64.zip) and extract it. Keep LastLight.exe and LastLight.pck together. Run LastLight.exe.

Use **W** to move forward along the trail and **S** to back up. Steer right with **D** toward the relay. Press **E** to activate it. Head uphill and steer left with **A** to help the climber. When the camera turns, keep moving forward toward the hut. Press **E** to finish. **R** restores the last checkpoint and **Esc** quits.

## Rebuild from the repository root

The [brief](last-light-brief.md) and [shared plan](last-light.plan.json) define the reference scenario. The source includes its GLBs and WAVs. Open [project.godot](last-light/project.godot) in Godot 4.5.1 or run the following commands with Python 3.9+, Godot and matching Windows export templates. Set the GODOT environment variable to the editor executable if it is outside PATH.

~~~sh
python playmason/pipeline.py plan examples/last-light.plan.json
python playmason/pipeline.py import examples/last-light
python playmason/pipeline.py run examples/last-light
python playmason/pipeline.py export examples/last-light build/LastLight.exe
python playmason/pipeline.py route examples/last-light.plan.json build/LastLight.exe build/reports
~~~

To regenerate the art before importing, set BLENDER to a Blender executable. The models were built with Blender 5.2.2. These commands replace the generated models and sound effects in the example project.

~~~sh
python playmason/pipeline.py art examples/art/make_models.py examples/last-light
python examples/art/make_audio.py
~~~

Use the Godot console executable on Windows to see import output. The ZIP includes the [Godot license](https://github.com/godotengine/godot/blob/4.5.1-stable/LICENSE.txt) and [third-party notices](https://github.com/godotengine/godot/blob/4.5.1-stable/COPYRIGHT.txt).

## Release playtest

The [input driver](last-light/route.gd) sends key events through the running Windows game. It checks an out-of-range interaction, activates the relay, finds the climber, moves away, restores the escort from disk, returns home and restarts. It uses a separate save directory. Both terrain cells must be present at each crossing.

The recorded run used Godot's OpenGL compatibility renderer at 1280 × 720, a 90 fps cap and an NVIDIA GeForce RTX 5050 Laptop GPU. The [measurement file](evidence/verified.json) contains the six events, settings, counters and budget results.

| Check | Observed | Target |
| --- | ---: | ---: |
| Route duration | 21.26 s | Complete and restart |
| Frames after warmup | 1,861 | At least 30 |
| Median frame time | 11.14 ms | Report |
| 95th percentile | 11.61 ms | ≤ 16.67 ms |
| Longest frame including capture work | 61.62 ms | Report |
| Maximum near the two cell crossings | 13.38 ms | ≤ 50 ms |
| Worst cell generation time | 25.61 ms | ≤ 100 ms |
| Engine-reported video memory at end | 31.75 MiB | ≤ 128 MiB |

The [trail](evidence/trail.png), [climber](evidence/climber.png), [escort](evidence/shelter.png) and [completion](evidence/complete.png) captures show the objectives and return route. Frame times include screenshot work. The memory counter measures renderer allocations at the end of a run. The separate plan estimate covers resident mesh and texture data. These figures characterize one short route on one computer. The automated run covers keyboard events and gameplay state. Audio mix and control feel still need human review.

For a different game, implement the [route contract](../playmason/pipeline.md) with its own inputs and acceptance checks. The Unreal adapter was checked separately using System.Core.Containers.Smoke in an empty Unreal 5.8 project.
