# PlayMason

Describe a game in everyday language or use a specialist to build one part of an existing game. PlayMason interviews you, turns your answers into a production plan and installs a build skill for your project once you approve the design.

## Play Last Light

Find a stranded climber on Echo Ridge and escort them home. The **Unreal Engine 5.8** version uses a procedural alpine valley, 8K snow maps and skeletal walking and running animations. This short mission still has stylized hikers and scenery.

[Download the Unreal build for Windows x64](https://github.com/Praharsh1409/playmason/releases/download/last-light-ue58-v1/LastLight-UE58-Windows-x64.zip) · [Source and build instructions](examples/LastLightUE/) · [Rendered test results](examples/LastLightUE/evidence/verified.json)

![Two hikers approach a timber lodge on Echo Ridge](examples/LastLightUE/concept-art/return-to-shelter.png)

*AI-generated concept art for Last Light’s visual direction.*

### Original Godot edition

The Godot version includes Blender generators, a shared specialist plan and a repeatable Windows playtest.

[Download for Windows x64](https://github.com/Praharsh1409/playmason/releases/download/last-light-v1/LastLight-Windows-x64.zip) · [Build and test the game](examples/README.md) · [Read the design brief](examples/last-light-brief.md)

## Production tools

The [Unreal workflow](playmason/unreal.md) helps Codex and Claude Code build a playable scene from visual references. The Unreal Python tool builds materials from photographed surfaces, supports UV tiling and can blend surfaces like snow over rock. Last Light's Unreal source uses it on the lodge and cliffs, and its C++ route checks those assignments in a rendered build.

The [pipeline commands](playmason/pipeline.md) validate specialist handoffs, estimate resident assets and preload distance, run Blender generators, import and export Godot projects, and launch or test Unreal projects. Instrumented Godot games can use the route runner to check gameplay events, screenshots, frame times and memory against the plan. Last Light includes a working input driver.

## Install

With Python 3.9+ and Git, run these commands from the root of your game project. Choose an unused sibling directory for the clone.

~~~sh
git clone https://github.com/Praharsh1409/playmason.git ../playmason
python ../playmason/install.py .
~~~

Use `python3` if needed. Append `--client claude` or `--client codex` for one client and tell the agent to keep that choice when it activates the build. The default installs the interview skill and all 25 specialists into both project skill directories. Open a fresh session in your project.

| Task | Codex | Claude Code |
| --- | --- | --- |
| Start a design interview | `$playmason` | `/playmason` |
| Plan a whole game or release milestone | `$playmason-game-plan` | `/playmason-game-plan` |
| Add a specific feature, such as combat | `$playmason-combat` | `/playmason-combat` |
| Continue an approved build | `$playmason-build` | `/playmason-build` |

## Choose a specialist

Use a specialist on its own with a plain-language request. For example, `$playmason-vfx add a snow gust that fades without obscuring the HUD` or `/playmason-save add checkpoints that preserve the rescue objective`. For a whole-game build, PlayMason uses the specialists that fit each approved milestone.

- **Design and gameplay** cover game planning, core loops, combat, NPC AI, narrative, progression, levels, and open worlds.
- **Art and movement** cover graphics, assets, VFX, audio, animation, locomotion, and physics.
- **Player and production systems** cover UI, input, accessibility, saves, multiplayer, localization, editor tools, performance, playtesting, and release.

See the [complete command catalog](playmason/specialists.md) for all 25 specialists.

## From idea to playable build

1. Answer in your own words. Say "you decide" for details you want the agent to propose.
2. Review the full prompt, including world dimensions, story structure, gameplay, production steps and quality checks. Correct any detail until the design fits.
3. Approve the current version and say whether to start building. The agent saves a versioned brief and runs the bundled activation script. Approval is conversational. The script checks the approval flag and section structure.
4. The resulting playmason-build skill embeds the agreed design and production instructions under `.claude/skills` and `.agents/skills` by default. Reopen the project if a new command is missing. The agent records progress in GAME-PROGRESS.md for future sessions.

Use playmason again to revise the design. The activation script checks for manual edits before replacing a generated skill. Review project files before sharing them because they contain your game concept.

The workflow covers small games through streamed open worlds, high-poly source art, animation, performance checks and 8K stills. The scripts use Python's standard library. You supply the coding assistant, engine, hardware and assets. The skill favors free tools. Assistant access can carry costs. Large games require iterative development and testing.

## Update an existing PlayMason project

Pull the latest changes in your PlayMason checkout and rerun the installer from the game project. It updates intact PlayMason installs and reports locally edited files that need review. Generated build skills are project-specific. To add specialist routing to an existing build, ask PlayMason to refresh the build skill from your current approved brief using activation's `--revise` option.

## Moving from QuestKiln or Game Director

Run the PlayMason installer in your existing game project. The renamed commands install into separate folders, leaving previous commands and customizations available. To continue a game, give PlayMason your latest approved brief and GAME-PROGRESS.md. Include any custom build instructions you want to carry forward. Confirm the imported brief to generate `playmason-build`.
