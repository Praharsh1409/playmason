"""Exercise the project installer and activation in temporary game folders."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
SPECIALISTS = set(path.parent.name for path in (ROOT / "specialists").glob("*/SKILL.md"))
BRIEF = """## Vision
Rescue climbers in a storm.
## Gameplay
Navigate, stabilize, return to base.
## World
One 1.8 km ridge with two shelters.
## Quality
Check boot contact on steep slopes.
## Implementation
Godot desktop with keyboard controls.
## Milestones
1. Build a path and walk it end to end.
2. Add the rescue and verify delivery at base.
## Acceptance
Complete a rescue and restart.
"""


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.brief = self.project / "brief.md"
        self.brief.write_text(BRIEF, encoding="utf-8")
        self.clients = [self.project / folder / "skills" for folder in (".agents", ".claude")]
        self.outputs = [client / "questkiln-build/SKILL.md" for client in self.clients]

    def invoke(self, *args, success=True):
        result = subprocess.run([sys.executable, *args], cwd=self.project, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_both(self):
        install = (ROOT / "install.py", ".")
        self.invoke(*install)
        self.invoke(*install)
        self.assertIn("questkiln-game-plan", SPECIALISTS)
        self.assertIn("questkiln-combat", SPECIALISTS)
        self.assertIn("questkiln-graphics", SPECIALISTS)
        self.assertIn("questkiln-vfx", SPECIALISTS)
        for client in self.clients:
            for specialist in SPECIALISTS:
                installed = client / specialist / "SKILL.md"
                self.assertEqual(installed.read_bytes(),
                                 (ROOT / "specialists" / specialist / "SKILL.md").read_bytes())
        activate = (self.clients[1] / "questkiln/activate.py", self.brief)
        self.invoke(*activate, success=False)
        self.brief.write_text("## Vision", encoding="utf-8")
        self.invoke(*activate, "--approved", success=False)
        self.assertFalse(any(path.exists() for path in self.outputs))
        self.brief.write_text(BRIEF, encoding="utf-8")
        self.invoke(*activate, "--approved")
        self.invoke(*activate, "--approved")
        for path in self.outputs:
            workflow = path.read_text(encoding="utf-8")
            self.assertIn(BRIEF, workflow)
            self.assertIn("questkiln/specialists.md", workflow)
        self.brief.write_text(BRIEF.replace("ridge", "valley"), encoding="utf-8")
        self.invoke(*activate, "--approved", success=False)
        self.invoke(*activate, "--approved", "--revise")
        first, second = self.outputs
        self.assertIn(b"valley", first.read_bytes())
        self.assertEqual(first.read_bytes(), second.read_bytes())
        second.write_bytes(second.read_bytes() + b"manual edits")
        self.brief.write_text(BRIEF, encoding="utf-8")
        self.invoke(*activate, "--approved", "--revise", success=False)
        self.assertIn(b"valley", first.read_bytes())
        self.assertTrue(second.read_bytes().endswith(b"manual edits"))

    def test_single(self):
        for name, client in zip(("codex", "claude"), self.clients):
            self.invoke(ROOT / "install.py", ".", "--client", name)
            self.assertFalse((client / "questkiln-build").exists())
            if name == "codex":
                self.assertFalse(self.clients[1].exists())
            options = [] if name == "codex" else ["--client", name]
            self.invoke(client / "questkiln/activate.py", self.brief, "--approved", *options)
            if name == "codex":
                self.assertFalse(self.outputs[1].exists())
            self.assertTrue((client / "questkiln-build/SKILL.md").exists())

    def test_install_preserves_edited_skill(self):
        install = (ROOT / "install.py", ".")
        self.invoke(*install, "--client", "codex")
        edited = self.clients[0] / "questkiln-vfx/SKILL.md"
        edited.write_bytes(edited.read_bytes() + b"\nProject-specific effect notes.\n")
        self.invoke(*install, success=False)
        self.assertTrue(edited.read_bytes().endswith(b"Project-specific effect notes.\n"))
        self.assertFalse(self.clients[1].exists())


if __name__ == "__main__":
    unittest.main()
