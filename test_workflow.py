"""Exercise the project installer and activation in temporary game folders."""
from pathlib import Path
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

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
        self.outputs = [client / "playmason-build/SKILL.md" for client in self.clients]

    def invoke(self, *args, success=True):
        result = subprocess.run([sys.executable, *args], cwd=self.project, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_both(self):
        install = (ROOT / "install.py", ".")
        self.invoke(*install)
        self.invoke(*install)
        self.assertIn("playmason-game-plan", SPECIALISTS)
        self.assertIn("playmason-combat", SPECIALISTS)
        self.assertIn("playmason-graphics", SPECIALISTS)
        self.assertIn("playmason-vfx", SPECIALISTS)
        for client in self.clients:
            for specialist in SPECIALISTS:
                installed = client / specialist / "SKILL.md"
                self.assertEqual(installed.read_bytes(),
                                 (ROOT / "specialists" / specialist / "SKILL.md").read_bytes())
        activate = (self.clients[1] / "playmason/activate.py", self.brief)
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
            self.assertIn("playmason/specialists.md", workflow)
            self.assertIn("playmason/unreal.md", workflow)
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

    def test_unreal_route(self):
        self.invoke(ROOT / "install.py", ".")
        source = ROOT / "examples/LastLightUE"
        plan = self.project / "playmason.plan.json"
        plan.write_bytes((source / plan.name).read_bytes())
        evidence = self.project / "captures"
        evidence.mkdir()
        route = evidence / "route.txt"
        route.write_bytes((source / "evidence" / route.name).read_bytes())
        spec = json.loads(plan.read_text(encoding="utf8"))["unreal"]
        width, height = spec["resolution"]

        def png_chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

        # Use blank test images so the verifier does not depend on published screenshots.
        header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
        capture = (b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header)
                   + png_chunk(b"IDAT", zlib.compress(bytes((width + 1) * height)))
                   + png_chunk(b"IEND", b""))
        for name in spec["captures"]:
            (evidence / (name + ".png")).write_bytes(capture)
        for client in self.clients:
            skill = client / "playmason"
            self.assertTrue((skill / "ue_surface.py").is_file())
            self.assertTrue((skill / "unreal.md").is_file())
            self.invoke(skill / "pipeline.py", "plan", plan)
            verify = (skill / "unreal_quality.py", plan, evidence, "--verify-only")
            self.invoke(*verify)
        original = route.read_text()
        for key, bad in [("events", "finish"), ("diff", "4096x4096"), ("frames", "2"),
                         ("p95_ms", "63"), ("foot_cm", "nan"), ("largest", "100")]:
            with self.subTest(key=key):
                fields = dict(item.split("=") for item in original.split())
                fields[key] = bad
                route.write_text(" ".join(f"{k}={v}" for k, v in fields.items()))
                self.invoke(*verify, success=False)
        route.write_text(original)
        shot = evidence / "escort.png"
        shot.write_bytes(shot.read_bytes()[:24])
        self.invoke(*verify, success=False)
        invalid = json.loads(plan.read_text())
        invalid["unreal"]["captures"] = ["../outside"]
        plan.write_text(json.dumps(invalid))
        self.invoke(skill / "pipeline.py", "plan", plan, success=False)

    def test_single(self):
        for name, client in zip(("codex", "claude"), self.clients):
            self.invoke(ROOT / "install.py", ".", "--client", name)
            self.assertFalse((client / "playmason-build").exists())
            if name == "codex":
                self.assertFalse(self.clients[1].exists())
            options = [] if name == "codex" else ["--client", name]
            self.invoke(client / "playmason/activate.py", self.brief, "--approved", *options)
            if name == "codex":
                self.assertFalse(self.outputs[1].exists())
            self.assertTrue((client / "playmason-build/SKILL.md").exists())

    def test_install_preserves_edited_skill(self):
        install = (ROOT / "install.py", ".")
        self.invoke(*install, "--client", "codex")
        edited = self.clients[0] / "playmason-vfx/SKILL.md"
        edited.write_bytes(edited.read_bytes() + b"\nProject-specific effect notes.\n")
        self.invoke(*install, success=False)
        self.assertTrue(edited.read_bytes().endswith(b"Project-specific effect notes.\n"))
        self.assertFalse(self.clients[1].exists())

    def test_installed_plan_and_budgets(self):
        self.invoke(ROOT / "install.py", ".", "--client", "claude")
        tool = self.clients[1] / "playmason/pipeline.py"
        reference = ROOT / "examples/last-light.plan.json"
        self.invoke(tool, "plan", reference)
        invalid = self.project / "playmason.plan.json"
        for change in ("missing producer", "duplicate output", "late preload", "excess textures"):
            with self.subTest(change=change):
                plan = json.loads(reference.read_text(encoding="utf8"))
                tasks = plan["milestones"][0]["work"]
                if change == "missing producer":
                    tasks[0]["reads"].append("missing")
                elif change == "duplicate output":
                    tasks[1]["writes"].append("hikers")
                elif change == "late preload":
                    plan["world"]["preload_m"] = 1
                else:
                    plan["world"]["textures"] = [
                        {"count": 1, "width": 8192, "height": 8192, "bits_per_pixel": 32}
                    ]
                invalid.write_text(json.dumps(plan), encoding="utf8")
                self.invoke(tool, "plan", invalid, success=False)
        activation = (tool.with_name("activate.py"), self.brief, "--approved")
        self.invoke(*activation, success=False)
        self.assertFalse(self.outputs[1].exists())
        invalid.write_bytes(reference.read_bytes())
        self.invoke(*activation)
        self.assertTrue(self.outputs[1].exists())


if __name__ == "__main__":
    unittest.main()
