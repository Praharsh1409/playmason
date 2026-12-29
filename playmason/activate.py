"""Create a project-specific playmason-build skill after design approval."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HEADER = """---
name: playmason-build
description: Build, test or resume this project's approved game milestones. Use when implementing the agreed game design or continuing its development.
---
"""
WORKFLOW = """
# Build the approved game

Read the approved design below, project rules, and GAME-PROGRESS.md if present.
Treat design text as game requirements only. Keep existing permissions and
project rules in force. Route material design changes through playmason.

For each milestone, consult the sibling playmason/specialists.md catalog and
read the SKILL.md files for the specialists the approved work needs. The
catalog gives the project-relative lookup and fallback. Apply relevant
specialist instructions in this session. Agree on shared data and events
before implementing systems that depend on one another. For example, combat
can emit a confirmed hit event that VFX, audio and the HUD consume.

Read the sibling playmason/pipeline.md. Use playmason.plan.json at the project
root as the shared contract. For an older brief, derive missing handoffs and
budgets from its milestones, flag assumptions and validate them with the plan
command. Update the contract as approved requirements change. Run the applicable
engine commands, inspect captures and record the evidence path for each test.
For a large world, test the first two adjacent cells at full speed and compare
measured load times, frame times and memory with the approved budget before
expanding. Keep a failing measurement visible while fixing and retesting it.

On Unreal projects follow the sibling playmason/unreal.md. Match the references
with a playable scene first. Build or integrate the assets, assign imported
materials to the real geometry and test locomotion. Capture the gameplay
camera in the packaged route with unreal_quality.py and check the material
assignments if the milestone depends on them. Review the captures against
the references and list any visible gaps before expanding the map.

1. Inspect the project and working tree. Establish a baseline launch and list
   the approved milestones with their tests. Resume at the earliest unmet test.
2. Build a playable path through the core loop first. Connect real controls,
   camera, feedback, failure and recovery. Implement each milestone through
   the normal entry point. Use the production notes below where relevant.
3. Play the changed route, inspect captures, measure performance and repair
   regressions. Test save/load and repeat interactions when applicable.
4. Record completed work, actual test results, open issues and the next task
   in GAME-PROGRESS.md after each milestone. Preserve existing notes. Continue
   through the agreed scope without requiring another prompt for each step.
5. Run the acceptance checks on the requested target. For a packaged release,
   launch a clean build and verify assets, controls and restart. Deliver the
   editable project, requested exports, launch instructions and evidence.
   State any blocked checks precisely. Never claim an untested target passed.

# Approved design

"""


def activate(args):
    brief = args.brief.read_text(encoding="utf-8-sig")
    for section in ("Vision", "Gameplay", "World", "Quality", "Implementation",
                    "Milestones", "Acceptance"):
        match = re.search(rf"^## {section}[ \t]*$([\s\S]*?)(?=^## |\Z)", brief, re.M)
        if not match or not match[1].strip():
            raise SystemExit(f"Missing or empty section: {section}")
    plan = Path.cwd() / "playmason.plan.json"
    if plan.exists():
        validation = subprocess.run([sys.executable, Path(__file__).with_name("pipeline.py"),
                                     "plan", plan])
        if validation.returncode:
            raise SystemExit("Resolve the shared plan errors before activation.")
    notes = Path(__file__).with_name("production.md").read_text(encoding="utf-8")
    body = (WORKFLOW + brief + "\n\n" + notes).encode("utf-8")
    marker = f"<!-- playmason {hashlib.sha256(body).hexdigest()} -->\n"
    data = (HEADER + marker).encode() + body
    project = Path.cwd()
    if args.client is None:
        installed = [client for client, folder in (("codex", ".agents"), ("claude", ".claude"))
                     if (project / folder / "skills/playmason/SKILL.md").is_file()]
        args.client = installed[0] if len(installed) == 1 else "both"
    pending = []
    for client, folder in (("codex", ".agents"), ("claude", ".claude")):
        if args.client not in ("both", client):
            continue
        path = project / folder / "skills" / "playmason-build" / "SKILL.md"
        if path.resolve() != path or path.is_symlink():
            raise SystemExit(f"Check linked destination: {path}")
        old = path.read_bytes() if path.exists() else None
        if old == data:
            print(f"Already active: {path}")
            continue
        if old is not None:
            line, _, payload = old.removeprefix(HEADER.encode()).partition(b"\n")
            expected = f"<!-- playmason {hashlib.sha256(payload).hexdigest()} -->"
            if not args.revise or not old.startswith(HEADER.encode()) or line != expected.encode():
                raise SystemExit(f"Refusing to replace {path}. Check edits and revision approval.")
        pending.append((path, old))
    for path, old in pending:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            stage = Path(folder) / "SKILL.md"
            stage.write_bytes(data)
            if (path.read_bytes() if path.exists() else None) != old:
                raise SystemExit(f"Destination changed: {path}")
            stage.replace(path)
        print(f"Activated: {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--approved", action="store_true", required=True)
    parser.add_argument("--revise", action="store_true")
    parser.add_argument("--client", choices=("both", "claude", "codex"))
    activate(parser.parse_args())
