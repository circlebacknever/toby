"""Compare installed skills with the last installation or a complete historical copy."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def git(*args: str) -> bytes:
    """Read the selected checkout without refreshing its index."""
    return subprocess.check_output(
        ["git", "--no-optional-locks", "-C", str(ROOT), *args], stderr=subprocess.PIPE
    )


def revision() -> str:
    if not (ROOT / ".git").exists():
        return "unversioned"
    commit = git("rev-parse", "--short", "HEAD").decode().strip()
    changes = git(
        "status",
        "--porcelain",
        "--",
        "skills",
        "AGENTS.md",
        "instructions",
        "output-styles",
    )
    return commit + (" with local changes" if changes else "")


def files_in(folder: Path) -> dict[str, bytes]:
    """Use the same paths and ordering as existing manifests."""
    files = {}
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder)
        if ".DS_Store" in relative.parts or "__pycache__" in relative.parts:
            continue
        if path.is_symlink():
            raise ValueError(f"Unexpected link: {path}")
        if path.is_file():
            files[relative.as_posix()] = path.read_bytes()
    return files


def checksum(files: dict[str, bytes]) -> str:
    digest = hashlib.sha256()
    for name, data in files.items():
        digest.update(name.encode() + b"\0" + data + b"\0")
    return digest.hexdigest()


def historical_copy(folder: Path, files: dict[str, bytes]) -> str | None:
    """Require every path and blob to match the same skill at a single revision."""
    if not files or not (ROOT / ".git").exists():
        return None
    path = f"skills/{folder.name}"
    blobs = git("hash-object", "--no-filters", *[str(folder / name) for name in files])
    installed = dict(zip(files, blobs.splitlines(), strict=True))
    for commit in git("log", "--format=%H", "--", path).decode().splitlines():
        entries = git("ls-tree", "-rz", commit, "--", path).split(b"\0")
        tracked = {}
        for entry in filter(None, entries):
            metadata, filename = entry.split(b"\t", 1)
            mode, _, blob = metadata.split()
            name = filename.decode().removeprefix(path + "/")
            if mode not in (b"100644", b"100755"):
                break
            tracked[name] = blob
        else:
            if tracked == installed:
                return commit[:12]
    return None


def read_manifest(path: Path) -> tuple[str, dict[str, str]]:
    recorded = {}
    revision_label = "unknown"
    if path.is_file():
        for line in path.read_text().splitlines():
            if line.startswith("# source "):
                revision_label = line.removeprefix("# source ")
            elif line:
                name, digest = line.split("\t", 1)
                if name in recorded:
                    raise ValueError(f"Repeated entry for {name} in {path}")
                recorded[name] = digest
    return revision_label, recorded


def write_manifest(destination: Path, manifest: Path) -> None:
    rows = [f"# source {revision()}"]
    for source in sorted((ROOT / "skills").glob("toby-*")):
        target = destination / source.name
        if source.is_dir() and not target.is_symlink():
            rows.append(f"{source.name}\t{checksum(files_in(target))}")
    manifest.write_text("\n".join(rows) + "\n")


def check_copy(source: Path, target: Path, expected: str | None) -> bool:
    """A recorded checksum takes precedence over checkout and history matches."""
    if target.is_symlink():
        return expected is None and target.resolve() == source.resolve()
    if not target.exists():
        if expected is not None:
            print(f"  recorded folder missing: {target}")
        return expected is None
    if not target.is_dir():
        return False
    installed = files_in(target)
    selected = files_in(source)
    if installed != selected:
        for name in sorted(installed.keys() | selected.keys()):
            if installed.get(name) != selected.get(name):
                print(f"  differs: {source.name}/{name}")
    if expected is not None:
        if checksum(installed) != expected:
            print(f"  checksum mismatch: {target}")
            return False
        return True
    if source.is_dir() and installed == selected:
        return True
    previous = historical_copy(target, installed)
    if previous:
        print(f"  {source.name} matches revision {previous}")
    return previous is not None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "write"))
    parser.add_argument("destination", type=Path)
    parser.add_argument("retired", nargs="*")
    args = parser.parse_args()
    destination = args.destination
    manifest = destination.parent / ".toby-manifest"
    if manifest.is_symlink():
        raise ValueError(f"Unexpected link: {manifest}")
    if args.action == "write":
        write_manifest(destination, manifest)
        return 0

    previous, recorded = read_manifest(manifest)
    print(f"Source: {ROOT} ({revision()})")
    print(f"Installed: {destination} ({previous if destination.exists() else 'new'})")
    conflicts = False
    sources = {p for p in (ROOT / "skills").glob("toby-*") if p.is_dir()}
    for name in args.retired:
        target = destination / name
        if target.exists() or target.is_symlink():
            sources.add(ROOT / "skills" / name)
    for source in sorted(sources):
        target = destination / source.name
        if not check_copy(source, target, recorded.get(source.name)):
            print(f"  skill directory already exists: {target}")
            conflicts = True
    return int(conflicts)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Cannot compare skills: {error}", file=sys.stderr)
        sys.exit(2)
