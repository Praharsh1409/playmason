"""Verify a rendered Unreal route against its project's PlayMason plan."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zlib


def check_spec(spec):
    for group in ("captures", "events"):
        entries = spec[group]
        if not isinstance(entries, list) or not entries or not all(
                isinstance(item, str) and re.fullmatch(r"[\w-]+", item) for item in entries):
            raise ValueError(f"Specify simple names for {group}")
    if len(set(spec["captures"])) != len(spec["captures"]):
        raise ValueError("Use distinct capture names")
    if not isinstance(spec["resolution"], list) or len(spec["resolution"]) != 2:
        raise ValueError("Expected width and height")
    if not isinstance(spec["maps"], dict) or not isinstance(spec["minimum"], dict):
        raise ValueError("Use named maps and minimum measurements")
    for size in [*spec["resolution"], *spec["maps"].values()]:
        if type(size) is not int or size <= 0:
            raise ValueError("Use positive integer dimensions")
    for value in [spec["fps"], *spec["minimum"].values()]:
        if type(value) not in (float, int) or not math.isfinite(value) or value <= 0:
            raise ValueError("Use finite positive targets")
    if spec["minimum"].get("frames", 0) < 30:
        raise ValueError("Measure at least 30 frames")


def valid_png(path, resolution):
    with path.open("rb") as image:
        if image.read(8) != b"\x89PNG\r\n\x1a\n":
            return False
        first, pixels = True, False
        while True:
            header = image.read(8)
            if len(header) != 8:
                return False
            length, kind = struct.unpack(">I4s", header)
            if length > path.stat().st_size:
                return False
            data = image.read(length)
            if image.read(4) != struct.pack(">I", zlib.crc32(kind + data)):
                return False
            if first:
                if kind != b"IHDR" or length != 13 or list(struct.unpack(">II", data[:8])) != resolution:
                    return False
                first = False
            if kind == b"IDAT" and length:
                pixels = True
            if kind == b"IEND":
                return pixels and not length


def verify(output, spec):
    fields = dict(item.split("=", 1) for item in (output / "route.txt").read_text().split())
    failures = []
    if fields["events"].split(",") != spec["events"]:
        failures.append("route events or their order")
    for key, minimum in spec["minimum"].items():
        observed = float(fields[key])
        if not math.isfinite(observed) or observed < minimum:
            failures.append(key)
    for name, size in spec["maps"].items():
        if fields[name] != f"{size}x{size}":
            failures.append(f"{name} resident resolution")
    for capture in spec["captures"]:
        if not valid_png(output / (capture + ".png"), spec["resolution"]):
            failures.append(capture)
    frame_time = float(fields["p95_ms"])
    if not math.isfinite(frame_time) or not 0 < frame_time <= 1000 / spec["fps"]:
        failures.append("95th percentile frame time")
    result = {"measurements": fields, "checks": spec, "failures": failures}
    (output / "verified.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    print(json.dumps(result, indent=2))
    if failures:
        raise ValueError("Failed checks: " + ", ".join(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("game", type=Path, help="UE project, packaged executable or existing evidence folder")
    parser.add_argument("reports", type=Path, nargs="?")
    parser.add_argument("--verify-only", action="store_true", help="Recheck existing route evidence")
    parser.add_argument("--editor", default=os.getenv("UNREAL_EDITOR", "UnrealEditor"))
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--offscreen", action="store_true", help="Render the route without taking foreground focus")
    args = parser.parse_args()
    spec = json.loads(args.plan.read_text(encoding="utf-8-sig"))["unreal"]
    check_spec(spec)
    game = args.game.resolve(strict=True)
    if args.verify_only:
        return verify(game, spec)
    if not args.reports:
        parser.error("Specify the output directory for a new run")
    args.reports.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="unreal-", dir=args.reports.resolve()))
    print(f"Evidence: {output}", flush=True)
    command = [args.editor, game, "-game"] if game.suffix == ".uproject" else [game]
    if args.offscreen:
        command.append("-RenderOffscreen")
    width, height = spec["resolution"]
    command.extend(["-windowed", "-unattended", "-nop4", "-nosplash", f"-ResX={width}",
                    f"-ResY={height}", "-RidgeTest=" + output.as_posix()])
    subprocess.run(command, cwd=game.parent, check=True, timeout=args.timeout)
    verify(output, spec)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        raise SystemExit(f"Unreal route failed: {error}") from error
