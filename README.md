# Game Director

Describe a game in everyday language. Game Director interviews you, turns your answers into a production prompt and installs a build skill for your project once you approve the design.

> I want a realistic mountain rescue game. I want to feel lost in the snow, but I don't want combat.

The agent might ask whether the player should navigate by landmarks or GPS, how long a rescue should take and whether the mountain opens up gradually. A ten-minute crossing at 3 m/s suggests a 1.8 km route before stops. You decide whether that feels right before the agent lays out the terrain.

## Install

With Python 3.9+ and Git, run these commands from the root of your game project. Choose an unused sibling directory for the clone.

~~~sh
git clone https://github.com/Praharsh1409/game-director-skill.git ../game-director-skill
python ../game-director-skill/install.py .
~~~

Use python3 if needed. Append `--client claude` or `--client codex` for one client and tell the agent to keep that choice when it activates the build. By default the installer copies the interview skill into both project skill directories. It leaves existing project instructions alone. Open a fresh session in your project.

| Client | Start your brief | Continue an approved build |
| --- | --- | --- |
| Claude Code | `/game-director I want a mountain rescue game` | `/game-build` |
| Codex | `$game-director I want a mountain rescue game` | `$game-build` |

## From idea to playable build

1. Answer in your own words. Say "you decide" for details you want the agent to propose.
2. Review the full prompt, including world dimensions, story structure, gameplay, production steps and quality checks. Correct any detail until the design fits.
3. Approve the current version and say whether to start building. The agent saves a versioned brief and runs the bundled activation script. Approval is conversational. The script checks the approval flag and section structure.
4. The resulting game-build skill embeds the agreed design and production instructions under `.claude/skills` and `.agents/skills` by default. Reopen the project if a new command is missing. The agent records progress in GAME-PROGRESS.md for future sessions.

Use game-director again to revise the design. The activation script checks for manual edits before replacing a generated skill. Review project files before sharing them because they contain your game concept.

The workflow covers small games through streamed open worlds, high-poly source art, animation, performance checks and 8K stills. The scripts use Python's standard library. You supply the coding assistant, engine, hardware and assets. The skill favors free tools. Assistant access can carry costs. Large games require iterative development and testing.
