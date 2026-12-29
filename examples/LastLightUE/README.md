# Last Light on Unreal Engine 5.8

A short third-person rescue on Echo Ridge. You follow a marked trail to a radio relay, find a stranded climber and lead them back to the lodge. The shelter and climber are 64 meters apart along the uphill axis. This is a single mission with stylized equipment, trees and buildings. The [Godot edition](../README.md) is still available.

[Download the first Win64 Development build](https://github.com/Praharsh1409/playmason/releases/download/last-light-ue58-v1/LastLight-UE58-Windows-x64.zip). Extract the entire ZIP and start the top-level LastLight.exe. The game uses DirectX 12. The latest surface and lighting work described below is available in the source build.

![A rescue ranger climbs a marked trail toward the Echo Ridge radio relay](concept-art/echo-ridge-relay.png)

*AI-generated concept art for Last Light’s visual direction.*

## Play

Use WASD to walk. Hold Left Shift to run. Move right toward the orange relay and press E within 1.65 m. Move left to the climber and press E again. The camera turns downhill. Walk forward toward the shelter and press E when your partner is nearby. Press E after completion for another rescue.

R restores a saved checkpoint, including after relaunch. Completing the rescue clears the checkpoint. Esc quits.

## Rebuild from source

Use Windows x64, Unreal Engine 5.8 with Templates and Feature Packs, a compatible Visual Studio C++ game development toolchain, the Windows SDK and Python 3.9 or newer. The tested engine was 5.8.4. Use the full repository so the sibling sound files are present. From its root in PowerShell run

~~~powershell
$ue = 'C:/Program Files/Epic Games/UE_5.8'
$project = (Resolve-Path examples/LastLightUE/LastLight.uproject).Path
$build = Join-Path (Get-Location) 'LastLightBuild'
python examples/LastLightUE/prepare.py $ue
~~~

The preparation script copies mannequin resources from the installed engine, downloads the nine material maps listed in prepare.py, checks the source files, builds the editor target and runs materials.py. Pass `--cache` with a directory containing those files to work offline. The material generator rebuilds graphs under /Game/Ridge and preserves existing named materials under /Game/PlayMason. Raw, Content and engine output folders are local.

Launch the editor and press Play, or package the game with

~~~powershell
& "$ue/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun "-project=$project" -noP4 -unattended -platform=Win64 -clientconfig=Development -build -cook -map=/Engine/Maps/Entry -stage -pak -compressed -archive "-archivedirectory=$build" -skipbuildeditor -nocompileeditor -nodebuginfo -utf8output
~~~

[Alpine.cpp](Source/LastLight/Alpine.cpp) creates the terrain, trees, crags, props, lighting and collision at runtime. It projects wood grain onto the lodge boards and uses vertex alpha to blend snow onto the rock. The entry map looks empty in edit mode. [Hikers.cpp](Source/LastLight/Hikers.cpp) fits quilted shells and packs to animated bones, drives the locomotion Blend Space with measured speed and adjusts boot pitch and height against the slope. [RidgeMode.cpp](Source/LastLight/RidgeMode.cpp) runs the rescue, HUD, save slots and test driver.

## Test the build

~~~powershell
python playmason/pipeline.py plan examples/LastLightUE/playmason.plan.json
python playmason/unreal_quality.py examples/LastLightUE/playmason.plan.json "$build/Windows/LastLight.exe" "$build/Reports" --offscreen
~~~

Use the [first release's plan](https://github.com/Praharsh1409/playmason/blob/last-light-ue58-v1/examples/LastLightUE/playmason.plan.json) with the first release ZIP. The current plan also requires the new rock, timber and glass materials. The runner prints the output folder containing the captures and verification report. To recheck that run later, pass the output folder in place of the executable and use `--verify-only` without a reports path.

The [recorded run](evidence/verified.json) used the packaged Win64 Development build on an NVIDIA GeForce RTX 5050 Laptop GPU at 1280 × 720. The scripted driver steered through character movement, used the gameplay interaction and save functions, and wrote to a separate slot. It checked out-of-range rejection, relay activation, climber pickup, checkpoint reload after moving away, escort, completion and restart. Physical keyboard input and other GPUs were untested.

| Measurement | Result |
| --- | --- |
| Frames after four seconds of warm-up | 9,184 |
| Median / 95th percentile / slowest frame | 6.07 / 8.33 / 154.91 ms |
| Procedural triangles in loaded sections / largest section | 3,984,590 / 500,000 |
| Sections with timber / snow-layered rock / lit windows | 1 / 8 / 1 |
| Resident base color, DirectX normal and roughness at end of route | 8192 × 8192 each |
| Peak player speed | 4.5 m/s |

The slowest frame is a visible hitch risk. Counts include geometry outside the camera view. The game requests full snow mip residency for ten minutes. The frame captures are 720p. The motion check measures cumulative left-foot vertical travel during movement, which detects a frozen pose but cannot establish believable contact or absence of sliding. Boot alignment is a local terrain adjustment. The game does not implement full-body IK.

The route captures show photographed grain on the lodge, snow blending over stone and brighter window glass. Character silhouettes, trees and the distant ridge still look stylized beside the concept art.

The packaged log also warned about Enhanced Input user settings during startup and lifetime management of the looping wind sound. The mission reads keys directly from the player controller. The automated route does not check user key bindings or audio continuity.

## Credits

[Snow 02](https://polyhaven.com/a/snow_02), [Rock 01](https://polyhaven.com/a/rock_01) and [Weathered Brown Planks](https://polyhaven.com/a/weathered_brown_planks) are from Poly Haven under CC0. The wind, signal and footstep sounds come from the [original sample](../last-light/). The Unreal mannequin skeleton and locomotion use the installed Epic template resources. The Windows download uses cooked assets.

Last Light uses Unreal® Engine. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere. Unreal® Engine, Copyright 1998 – 2026, Epic Games, Inc. All rights reserved.
