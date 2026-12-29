"""Install the QuestKiln skill suite into a game project with Python 3.9+."""
import argparse
import hashlib
from pathlib import Path
import shutil
import tempfile

RECEIPT = ".questkiln-install"
# Pre-suite installs had no receipt. This is the fingerprint of release 5db1f2c.
LEGACY_CORE = "54bc2b49c91c669e6f038003bf80fffb2c4d4dc19ef2bc2e96e4f75ff3e9c74d"


def fingerprint(folder):
    digest = hashlib.sha256()
    for path in sorted(folder.iterdir()):
        if path.is_symlink() or not path.is_file():
            raise SystemExit(f"Review custom files before upgrading: {path}")
        if path.name != RECEIPT:
            contents = path.read_bytes().replace(b"\r\n", b"\n")
            digest.update(path.name.encode() + b"\0" + hashlib.sha256(contents).digest())
    return digest.hexdigest()


def install(project, client):
    root = Path(__file__).resolve().parent
    sources = [root / "questkiln", *sorted(
        skill.parent for skill in (root / "specialists").glob("*/SKILL.md")
    )]
    packages = [(source, fingerprint(source)) for source in sources]
    roots = {"codex": ".agents", "claude": ".claude"}
    project = project.resolve(strict=True)
    targets = []
    for name, folder in roots.items():
        if client not in (name, "both"):
            continue
        for source, expected in packages:
            target = project / folder / "skills" / source.name
            if target.resolve() != target or target.is_symlink():
                raise SystemExit(f"Check linked destination: {target}")
            if target.exists() and not target.is_dir():
                raise SystemExit(f"Existing path is not a skill folder: {target}")
            current = fingerprint(target) if target.exists() else None
            if current == expected:
                print(f"Already installed: {target}")
                continue
            if current is not None:
                receipt = target / RECEIPT
                managed = receipt.is_file() and receipt.read_bytes() == (current + "\n").encode()
                legacy = source.name == "questkiln" and current == LEGACY_CORE
                if not (managed or legacy):
                    raise SystemExit(f"Existing skill has local changes or is unmanaged: {target}")
            targets.append((source, target, expected, current))
    for source, target, expected, current in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        stage_root = Path(tempfile.mkdtemp(prefix=".questkiln-", dir=target.parent))
        stage = stage_root / "incoming"
        backup = stage_root / "previous"
        try:
            shutil.copytree(source, stage)
            (stage / RECEIPT).write_bytes((expected + "\n").encode())
            latest = fingerprint(target) if target.exists() else None
            if latest != current:
                raise SystemExit(f"Destination changed: {target}")
            if current is not None:
                target.rename(backup)
            stage.rename(target)
        except BaseException:
            if backup.exists() and not target.exists():
                backup.rename(target)
            if backup.exists():
                print(f"Previous skill preserved at: {backup}")
            else:
                shutil.rmtree(stage_root)
            raise
        shutil.rmtree(stage_root)
        print(f"{'Updated' if current is not None else 'Installed'}: {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--client", choices=("codex", "claude", "both"), default="both")
    args = parser.parse_args()
    install(args.project, args.client)
