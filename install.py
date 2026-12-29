"""Install the interview skill into a game project with Python 3.9+."""
import argparse
from pathlib import Path
import shutil
import tempfile


def install(project, client):
    source = Path(__file__).resolve().parent / "game-director"
    roots = {"codex": ".agents", "claude": ".claude"}
    project = project.resolve(strict=True)
    targets = []
    for name, folder in roots.items():
        if client not in (name, "both"):
            continue
        target = project / folder / "skills" / source.name
        if target.resolve() != target or target.is_symlink():
            raise SystemExit(f"Check linked destination: {target}")
        if target.exists():
            if all((target / file.name).is_file() and
                   (target / file.name).read_bytes() == file.read_bytes()
                   for file in source.iterdir() if file.is_file()):
                print(f"Already installed: {target}")
                continue
            raise SystemExit(f"Existing installation differs: {target}")
        targets.append(target)
    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as temp:
            stage = Path(temp) / source.name
            shutil.copytree(source, stage, ignore=shutil.ignore_patterns("__pycache__"))
            stage.rename(target)
        print(f"Installed: {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--client", choices=("codex", "claude", "both"), default="both")
    args = parser.parse_args()
    install(args.project, args.client)
