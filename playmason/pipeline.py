"""PlayMason project checks and local engine commands. Python 3.9+."""
import argparse
import json
import math
import os
from pathlib import Path
import platform
import re
import struct
import subprocess
import sys
import tempfile


def require(condition, message):
    if not condition:
        raise ValueError(message)


def positive(value):
    require(type(value) in (float, int) and math.isfinite(value) and value > 0,
            f"Expected a positive number, got {value!r}")
    return value


def budget(world):
    """Resident mesh and texture estimate, excluding render targets and engine overhead."""
    cells = positive(world["resident_cells"])
    memory = cells * positive(world["mesh_mib_per_cell"])
    for atlas in world["textures"]:
        pixels = positive(atlas["width"]) * positive(atlas["height"])
        mip_factor = 4 / 3 if atlas.get("mips", True) else 1
        memory += pixels * positive(atlas["bits_per_pixel"]) * positive(atlas["count"]) * mip_factor / 8 / 2**20
    speed = positive(world["speed_mps"])
    required = speed * positive(world["load_ms"]) / 1000 + positive(world["margin_m"])
    require(required <= positive(world["preload_m"]), f"Preload at least {required:.2f} m")
    require(memory <= positive(world["memory_mib"]), f"Resident assets need {memory:.2f} MiB")
    return {"travel_seconds": positive(world["route_m"]) / speed,
            "resident_mib": memory, "minimum_preload_m": required}


def names(items):
    require(isinstance(items, list) and all(isinstance(i, str) and i.strip() for i in items),
            "Expected a list of nonempty names")
    return items


def check_plan(plan):
    catalog = Path(__file__).with_name("specialists.md").read_text(encoding="utf8")
    skills = set(re.findall(r"^\| `playmason-([a-z-]+)` \|", catalog, re.M))
    producers = {}
    require(plan["milestones"], "Include at least one milestone")
    for milestone in plan["milestones"]:
        require(milestone["name"].strip() and milestone["check"].strip() and milestone["work"],
                "Each milestone needs a name, work and a playable check")
        for task in milestone["work"]:
            owner = task["owner"]
            require(owner in skills, f"Unknown specialist {owner}")
            for item in names(task["reads"]):
                require(item in producers, f"{owner} needs an earlier producer for {item}")
            require(task["writes"], f"Specify outputs for {owner}")
            for item in names(task["writes"]):
                require(item not in producers, f"Duplicate ownership of {item}")
                producers[item] = owner
        print(milestone["name"], "-", milestone["check"])
    if "world" in plan:
        print(json.dumps(budget(plan["world"]), indent=2))
    if "unreal" in plan:
        # Keep the installed skill directory free of Python cache files.
        sys.dont_write_bytecode = True
        from unreal_quality import check_spec
        check_spec(plan["unreal"])
    if "checks" in plan:
        checks = plan["checks"]
        require(names(checks["events"]), "Specify route events in order")
        for shot in names(checks["captures"]):
            require(re.fullmatch(r"[a-zA-Z0-9_-]+", shot), "Use simple screenshot names")
        positive(checks["fps"])


def verify(plan, output):
    result = json.loads((output / "result.json").read_text(encoding="utf8"))
    checks = plan["checks"]
    require(result["renderer"] != "headless", "A rendered route is required")
    require(result["events"] == checks["events"], "Route events differ from the approved checks")
    require(result["frame_count"] >= 30, "Insufficient rendered frames")
    for name in checks["captures"]:
        path = output / (name + ".png")
        with path.open("rb") as image:
            header = image.read(24)
        require(header.startswith(b"\x89PNG\r\n\x1a\n") and len(header) == 24, f"Bad PNG {name}")
        dimensions = struct.unpack(">II", header[16:24])
        require(min(dimensions) > 0 and list(dimensions) == result["resolution"], f"Wrong size {name}")
        if "resolution" in checks:
            require(list(dimensions) == checks["resolution"], f"Outside resolution target: {name}")
    failures = []
    if positive(result["p95_ms"]) > 1000 / checks["fps"]:
        failures.append("frame time")
    if "video_mib" in checks:
        if positive(result["video_bytes"]) > positive(checks["video_mib"]) * 2**20:
            failures.append("reported video memory")
    if "min_crossings" in checks:
        if result["crossings"] < positive(checks["min_crossings"]):
            failures.append("region crossings")
        if positive(result["seam_peak_ms"]) > positive(checks["max_seam_ms"]):
            failures.append("boundary frame time")
    if "world" in plan:
        world = plan["world"]
        if positive(result["worst_cell_ms"]) > world["load_ms"]:
            failures.append("cell generation")
        if positive(result["peak_forward_mps"]) < world["speed_mps"] * .99:
            failures.append("maximum travel speed")
    report = dict(result, host=platform.system(), architecture=platform.machine(), failures=failures)
    (output / "verified.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print(json.dumps(report, indent=2))
    require(not failures, "Outside budget: " + ", ".join(failures))


def execute(command, timeout=300, cwd=None):
    subprocess.run(command, check=True, timeout=timeout, cwd=cwd)


def run_route(args, plan):
    game = args.game.resolve(strict=True)
    args.out.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="route-", dir=args.out.resolve()))
    print(f"Evidence: {output}", flush=True)
    log = output / "engine.log"
    execute([game, "--log-file", log, "--", "--route", output], args.timeout, game.parent)
    require("ERROR:" not in log.read_text(encoding="utf8"), f"Inspect engine errors in {log}")
    verify(plan, output)


def run_godot(args):
    project = args.project.resolve(strict=True)
    require((project / "project.godot").exists(), "Expected a Godot project directory")
    command = [args.godot, "--path", project]
    if args.action == "run":
        execute(command, timeout=None)
        return
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / "godot.log"
        command.extend(["--headless", "--log-file", log])
        if args.action == "import":
            command.append("--import")
        else:
            args.target.parent.mkdir(parents=True, exist_ok=True)
            command.extend(["--export-release", args.preset, args.target.resolve()])
        execute(command)
        require("ERROR:" not in log.read_text(encoding="utf8"), "Godot reported an error")
        if args.action == "export":
            require(args.target.stat().st_size, "Empty export")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("plan").add_argument("plan", type=Path)
    route = commands.add_parser("route")
    route.add_argument("plan", type=Path)
    route.add_argument("game", type=Path)
    route.add_argument("out", type=Path)
    route.add_argument("--timeout", type=int, default=120)
    art = commands.add_parser("art")
    art.add_argument("script", type=Path)
    art.add_argument("out", type=Path)
    art.add_argument("--blender", default=os.getenv("BLENDER", "blender"))
    for action in ("import", "run", "export"):
        engine = commands.add_parser(action)
        engine.add_argument("project", type=Path)
        engine.add_argument("--godot", default=os.getenv("GODOT", "godot"))
        if action == "export":
            engine.add_argument("target", type=Path)
            engine.add_argument("--preset", default="Windows Desktop")
    unreal = commands.add_parser("unreal")
    unreal.add_argument("project", type=Path)
    unreal.add_argument("--editor", default=os.getenv("UNREAL_EDITOR", "UnrealEditor"))
    unreal.add_argument("--test", help="Run a named Unreal automation test instead of launching the game")
    args = parser.parse_args()
    if args.action in ("plan", "route"):
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        check_plan(plan)
        if args.action == "route":
            run_route(args, plan)
    elif args.action == "art":
        execute([args.blender, "--background", "--factory-startup", "--python-exit-code", "1",
                 "--python", args.script.resolve(strict=True), "--", args.out.resolve()])
    elif args.action == "unreal":
        command = [args.editor, args.project.resolve(strict=True)]
        if args.test:
            require(re.fullmatch(r"[A-Za-z0-9_. -]+", args.test), "Invalid test name")
            with tempfile.TemporaryDirectory() as tmp:
                command.extend(["-unattended", "-nop4", "-nosplash", "-NullRHI",
                                "-ExecCmds=Automation RunTests " + args.test,
                                "-TestExit=Automation Test Queue Empty", "-ReportExportPath=" + tmp])
                execute(command, timeout=900)
                report = json.loads((Path(tmp) / "index.json").read_text(encoding="utf-8-sig"))
                require(report["succeeded"] > 0 and report["failed"] == 0, "Unreal tests did not pass")
        else:
            execute(command + ["-game"], timeout=None)
    else:
        run_godot(args)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"PlayMason check failed: {exc}") from exc
