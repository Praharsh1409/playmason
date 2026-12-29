# Building and testing a high-detail Unreal scene

Use these steps for Unreal projects. The commands below use a Windows installation of 5.8. Set `$skill` to the installed playmason directory for the active client. Run from the game project root.

## Translate the brief into shots

1. Record the platform, GPU, VRAM, display resolution, frame budget, closest viewing distance and approved visual references. Identify one hero object, the movement players will repeat most often and the hardest lighting transition. Choose a short path that exposes all three.
2. Capture a close inspection, a moving shot at gameplay distance and a distant silhouette. Fix the lens, exposure, time of day and camera marks for comparisons. Identify what should change in each image, such as boot tread visible against wet snow or shadows staying attached during a turn.
3. Build a playable section at real scale with collision, an objective and recovery. Maintain that route as assets change. For a streamed world extend it across two loaded cells and back, including a high-speed crossing, unloading and a save between cells. Measure load stalls and memory before repeating the layout.
4. Allocate work and test targets in playmason.plan.json. Keep a list of approved references, original or licensed source files, asset paths and redistribution terms. Never include a local marketplace library in a public source tree.

## Build the reference as a playable scene

For a photorealistic brief, break down each image by what the player can inspect. For the Last Light shelter, the foreground needs pressed snow and layered stone, the building needs visibly distinct timber, trim and warm glass, and the characters need credible gear and planted boots. Put these requirements in the work plan with an owner, an in-game observation and the asset or authoring method.

1. Block the route and camera using real dimensions. Match near, middle and far silhouettes to the reference. Test navigation and collision before replacing the blockout.
2. Source scanned surfaces or author PBR maps from permitted source material. Place a small number of detailed assets where players see them up close. Use lower-cost variants beyond that. For a close-up character, review the silhouette, cloth folds, straps, seams and skin or covered-face materials with a skinned mesh in motion before dressing the full level.
3. Build and assign the materials on the game geometry. Blend complete material layers at contacts such as snow over rock, dirt on boots and mud at puddle edges. Match the world size of visible texture detail, and visually inspect exposed seams under angled light. Concept art belongs beside the capture during review. The shipped image should come from the game camera, player movement and normal level entry point.
4. Lock a repeatable gameplay camera, time of day and exposure for visual review. Compare a package capture at close range, a capture while traversing and a wide shot. Compare silhouettes, material scale, contact shadows, character contact and exposure. Use the frame and memory budget to decide where to reduce costs. Treat remaining visible differences as specific work items even if the telemetry passes.

## Build the surface at the right scale

- Check scale in centimeters. Sculpt the silhouette and large breaks first. Keep a high-density source, inspect the game mesh in wireframe and record triangle counts for both. Compare Nanite on supported static meshes with explicit LODs on the target. Test fallback geometry, collision, bounds, thin shapes and material seams. Budget skeletal meshes separately. For dynamic procedural sections, measure creation time and triangle counts per section.
- Calculate density from the closest visible patch. A square 8192 map spanning four meters gives 2048 texels per meter. Compare 4K and 8K crops there with identical lighting. Check repetition at a distance. Use macro color and fine normals at independent scales when necessary.
- Check source detail at full size before import. Upscaling a blurry texture cannot recover detail. A full mip chain for one 8192² map at 8 bits per pixel costs about 85.3 MiB. Budget simultaneous maps, streamed cells, buffers and transient allocations. Inspect the cooked dimensions and actual resident mips after streaming settles. Avoid pinning a whole level at maximum resolution.

### Import a local PBR set

Enable PythonScriptPlugin in the editor. Save this file as `playmason.surface.json` beside the .uproject, substituting the three licensed source files. Give each texture a distinct simple filename and the set a fresh name. This importer targets opaque nonmetal surfaces with a DirectX normal and grayscale roughness.

~~~json
{
  "name": "Snow",
  "diff": "Raw/snow_02_diff_8k.jpg",
  "nor_dx": "Raw/snow_02_nor_dx_8k.jpg",
  "rough": "Raw/snow_02_rough_8k.jpg"
}
~~~

~~~powershell
$skill = (Resolve-Path .agents/skills/playmason).Path
$ue = 'C:/Program Files/Epic Games/UE_5.8'
$project = (Get-Item *.uproject).FullName
& "$ue/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" $project -run=pythonscript "-script=$skill/ue_surface.py" -unattended -nullrhi -nop4 -nosplash
~~~

For Claude use `.claude/skills/playmason`. The importer saves a material and textures in `/Game/PlayMason/Snow`. It connects color in sRGB and normal and roughness as data, with an 8192 cap and conventional streaming. It refuses existing named assets. Inspect any partial import before retrying. Assign the material to a mesh, include it in the cook, inspect UV scale and check shader errors under the target renderer. The import command alone cannot assess rendering.

Set `tiling` to a pair such as `[2, 2]` to repeat the maps twice across each UV axis. Use `vertex_tint: true` to multiply the base color by mesh vertex RGB. Set `overlay` to a second set with the same three map keys and optional tiling. The material blends color, normal and roughness using mesh vertex alpha. Author 0 for the substrate, 1 for full coverage and a narrow transition. Check at mesh seams that duplicate vertices have matching alpha and UV tiling. Each map can reuse a compatible, nonvirtual texture already imported at a `/Game/…` asset path. Reused textures keep their existing settings. To import several named materials in one command, put the entries in an array under `surfaces`.

Last Light uses the builder for lodge timber and for rock blended with the existing snow material textures. Its route also counts procedural sections assigned to those materials and the window material. Use a similar check for critical assets that can silently fall back in a cooked build.

## Light and animate the route

- Match the primary light to the reference. Test skylight, indirect light and contact shadows with neutral surfaces before grading. Profile Lumen, virtual shadows, atmospheric scattering and reflections separately on the intended hardware. Compare a camera pan and a stationary shot for unstable detail, ghosting and shadow loss.
- Confirm retarget pose and bone axes. Choose whether root motion or movement physics controls displacement for each action. Read the Blend Space axis names and ranges. Feed measured local direction and speed. Match cycle distance to speed and tune starts, braking, pivots and carried weight.
- During contact, track each planted boot in world space against the support surface. Measure sliding and penetration during the contact window. Check heel and toe on slopes, solve pelvis and ankle offsets when needed and blend out during swing. Test turns, interrupted interactions, stairs and abrupt stops in slow motion. Review clipping and camera response at normal speed. Cumulative bone travel only detects motion.

## Verify a packaged game

Implement a test driver in the project. Read the `-RidgeTest=` output directory, isolate test saves, steer through the real movement system, call gameplay actions, check the resulting state and quit on success or timeout. Leave normal launches alone. Write one PNG per named capture and a UTF-8 route.txt with whitespace-separated key=value fields. Wait for screenshot writes before quitting.

[Last Light's C++ driver](https://github.com/Praharsh1409/playmason/blob/main/examples/LastLightUE/Source/LastLight/RidgeMode.cpp) and [plan](https://github.com/Praharsh1409/playmason/blob/main/examples/LastLightUE/playmason.plan.json) show the full contract. Adapt this example `unreal` section to the agreed milestones.

~~~json
{
  "unreal": {
    "events": ["start", "recover", "finish"],
    "captures": ["approach", "finish"],
    "resolution": [1920, 1080],
    "minimum": {"frames": 300, "largest": 100000, "speed_cm_s": 400},
    "maps": {"diff": 8192, "nor_dx": 8192, "rough": 8192},
    "fps": 60
  }
}
~~~

For that example a matching record could read

~~~text
events=start,recover,finish frames=1600 p95_ms=15.8 largest=120000 speed_cm_s=450 diff=8192x8192 nor_dx=8192x8192 rough=8192x8192
~~~

Record frame deltas in milliseconds after a stated warm-up. Include worst-frame time in the report even if the 95th percentile passes. Measure each map at runtime with cooked dimensions shifted by the number of missing top mips. Define exactly what each custom minimum measures. Use an empty maps object for games without a texture requirement.

~~~powershell
python "$skill/pipeline.py" plan playmason.plan.json
python "$skill/unreal_quality.py" playmason.plan.json .\Windows\Game.exe .\Reports --offscreen
~~~

Replace the executable with the extracted build. A .uproject also works with `--editor` and the path to UnrealEditor.exe. Omit `--offscreen` for a visible run. To recheck existing files, pass the evidence directory instead of the executable and use `--verify-only` without a reports argument.

Read verified.json and inspect every capture. Log the machine, settings, hitches, remaining visual differences and any untested input devices. Verify physical controls separately when required. Never infer photorealism, motion quality or an 8K display from asset dimensions.
