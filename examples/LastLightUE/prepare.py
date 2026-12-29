"""Prepare Last Light in a local UE 5.8 installation with the Third Person resources."""
import argparse
import hashlib
import shutil
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "LastLight.uproject"
MAPS = {
    "diff": "e7f966fb266709deee9e6974dcb724f0",
    "nor_dx": "5b986c6565f03750f3d2dea7e94791e5",
    "rough": "1bd66951796c80e60f1e8e64082a487e",
}


def prepare(engine, cache):
    characters = engine / "Templates/TemplateResources/High/Characters/Content/Mannequins"
    if not characters.is_dir():
        raise SystemExit("Install UE 5.8 Templates and Feature Packs first.")
    destination = ROOT / "Content/Characters/Mannequins"
    if not destination.exists():
        stage = ROOT / "Intermediate/Mannequins"
        shutil.copytree(characters, stage, dirs_exist_ok=True)
        destination.parent.mkdir(exist_ok=True, parents=True)
        stage.rename(destination)
    raw = ROOT / "Raw"
    raw.mkdir(exist_ok=True)
    for role, checksum in MAPS.items():
        name = f"snow_02_{role}_8k.jpg"
        path = raw / name
        if path.exists():
            data = path.read_bytes()
        elif cache:
            data = (cache / name).read_bytes()
        else:
            url = "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/8k/snow_02/" + name
            request = urllib.request.Request(url, headers={"User-Agent": "PlayMason Last Light"})
            with urllib.request.urlopen(request, timeout=180) as response:
                data = response.read()
        if hashlib.md5(data, usedforsecurity=False).hexdigest() != checksum:
            raise SystemExit(f"Source file changed or incomplete: {name}")
        if not path.exists():
            path.write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--stage-only", action="store_true")
    args = parser.parse_args()
    prepare(args.engine, args.cache)
    if not args.stage_only:
        subprocess.run([args.engine / "Engine/Build/BatchFiles/Build.bat", "LastLightEditor",
                        "Win64", "Development", f"-Project={PROJECT}", "-WaitMutex"], check=True)
        subprocess.run([args.engine / "Engine/Binaries/Win64/UnrealEditor-Cmd.exe", PROJECT,
                        "-run=pythonscript", f"-script={ROOT / 'materials.py'}", "-unattended",
                        "-nullrhi", "-nop4", "-nosplash"], check=True)
