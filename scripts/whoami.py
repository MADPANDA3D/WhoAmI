"""Optional WhoAmI setup and read-only routing. All paths are explicit."""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
SHARED = ("GLOBAL.md", "STANDARDS.md", "PROJECTS.md")
LOCAL = ("CONTEXT.md", "HANDOVER.md", "MEMORY.md", "BUGS.md")


def plain(path: Path) -> Path:
    if path.is_symlink() or path.is_junction():
        raise ValueError(f"Refusing linked path: {path}")
    return path


def record(path: Path) -> Path:
    if plain(path).exists() and (not path.is_file() or path.stat().st_nlink != 1):
        raise ValueError(f"Expected a regular, unlinked file: {path}")
    return path


def guard_tracking(notes: Path) -> None:
    if any(key in os.environ for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")):
        raise ValueError("Run outside a redirected Git environment")
    if any((parent / ".git").exists() for parent in notes.parents):
        tracked = subprocess.run(
            ["git", "ls-files", "--", ".whoami"],
            cwd=notes.parent,
            capture_output=True,
            check=False,
        )
        if tracked.returncode or tracked.stdout:
            raise ValueError(
                f"Cannot verify untracked notes at {notes}. Check git ls-files -- .whoami"
            )


def directory(path: Path) -> Path:
    if not path.is_dir():
        raise ValueError(f"Expected an existing directory: {path}")
    return path.resolve(strict=True)


def project(base: Path, name: str) -> Path:
    root = base
    if name != ".":
        for part in name.split("/"):
            if not re.fullmatch(r"[\w-][\w. -]*", part) or part.endswith((" ", ".")):
                raise ValueError(f"Invalid relative project path: {name!r}")
            root = plain(root / part)
    return directory(root)


def registry(base: Path, requested: list[str], setup: bool) -> list[Path]:
    index = record(plain(base / ".whoami") / "PROJECTS.md")
    if index.exists() or not setup:
        lines = index.read_text(encoding="utf-8").splitlines()
        if not lines or lines[0] != "# Projects":
            raise ValueError("Expected # Projects at the start of PROJECTS.md")
        names = []
        for line in lines[1:]:
            if not line.strip():
                continue
            match = re.fullmatch(r"- `([^`]+)`", line)
            if not match:
                raise ValueError("Invalid project entry in PROJECTS.md")
            names.append(match[1])
        if requested and requested != names:
            raise ValueError(
                "Registry differs. Review PROJECTS.md before adding roots."
            )
    else:
        names = requested or ["."]
    roots = [project(base, name) for name in names]
    if not roots or len(set(roots)) != len(roots):
        raise ValueError("Expected one or more distinct project roots")
    return roots


def route(base: Path, roots: list[Path], target: Path) -> Path:
    here = directory(target)
    while here.is_relative_to(base):
        if here in roots:
            return here
        if (here / ".git").exists() or here == base:
            break
        here = here.parent
    raise ValueError("No registered project for this directory or checkout")


def loader(base: Path, root: Path) -> str:
    shared = "../" * len(root.relative_to(base).parts) + ".whoami"
    return (
        (TEMPLATES / "AGENTS.md.in")
        .read_text(encoding="utf-8")
        .replace("{{shared}}", shared)
    )


def files(base: Path, roots: list[Path]) -> dict[Path, str]:
    index = "# Projects\n\n" + "".join(
        f"- `{root.relative_to(base).as_posix()}`\n" for root in roots
    )
    result = {}
    for root in dict.fromkeys([base, *roots]):
        notes = plain(root / ".whoami")
        guard_tracking(notes)
        guard = record(notes / ".gitignore")
        if notes.exists() and any(notes.iterdir()) and not guard.is_file():
            raise ValueError(f"Review existing notes before setup: {notes}")
        result[guard] = "*\n"
        if root == base:
            result[notes / "PROJECTS.md"] = index
            for name in SHARED[:-1]:
                result[notes / name] = (TEMPLATES / "shared" / name).read_text(
                    encoding="utf-8"
                )
        if root in roots:
            for name in LOCAL:
                result[notes / name] = (TEMPLATES / "project" / name).read_text(
                    encoding="utf-8"
                )
            result[root / "AGENTS.md"] = loader(base, root)
    return result


def verify(base: Path, roots: list[Path], setup: bool) -> None:
    plan = files(base, roots)
    missing = []
    manual = []
    for path, content in plan.items():
        if not record(path).exists():
            missing.append(path)
            current = ""
        else:
            current = path.read_text(encoding="utf-8")
            if not current.strip() or (
                path.name == ".gitignore" and current.splitlines() != ["*"]
            ):
                raise ValueError(f"Empty or incompatible file: {path}")
        if path.name == "AGENTS.md":
            if (path.parent / "AGENTS.override.md").exists():
                manual.append(f"Review overriding instructions in {path.parent}")
            if not current and (path.parent / "CLAUDE.md").exists():
                missing.remove(path)
                manual.append(f"Review CLAUDE.md before introducing {path}")
            if content.strip() not in current and path not in missing:
                manual.append(f"Merge this block manually into {path}\n{content}")
    if setup:
        for path in missing:
            path.parent.mkdir(mode=0o700, exist_ok=True)
            with path.open("x", encoding="utf-8") as output:
                output.write(plan[path])
            print("Created", path)
    else:
        manual.extend(f"Missing {path}" for path in missing)
    if manual:
        raise ValueError("\n".join(manual))
    print(f"Checked {len(roots)} project(s)")


def context(base: Path, root: Path, topic: str) -> None:
    if not topic.strip():
        raise ValueError("Supply a non-empty topic")
    notes = plain(root / ".whoami")
    required = [root / "AGENTS.md", *(base / ".whoami" / f for f in SHARED)]
    for path in [*required, *(notes / f for f in LOCAL)]:
        if not record(path).is_file():
            raise ValueError(f"Missing {path}")
        if path.name not in LOCAL[2:]:
            print("Read", path)
            continue
        with path.open(encoding="utf-8") as source:
            for number, line in enumerate(source, 1):
                if topic.casefold() in line.casefold():
                    print(f"{path}:{number}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("init", "check", "route", "context"):
        command = commands.add_parser(action)
        command.add_argument("workspace", type=Path)
        if action == "init":
            command.add_argument("projects", nargs="*", metavar="RELATIVE_PROJECT")
        if action in ("route", "context"):
            command.add_argument("target", type=Path)
        if action == "context":
            command.add_argument("topic")
    args = parser.parse_args()
    try:
        base = directory(args.workspace)
        setup = args.action == "init"
        roots = registry(base, args.projects if setup else [], setup)
        if args.action in ("init", "check"):
            verify(base, roots, setup)
        else:
            root = route(base, roots, args.target)
            if args.action == "route":
                print(root)
            else:
                context(base, root, args.topic)
    except (OSError, ValueError, RuntimeError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    if sys.version_info < (3, 12):
        sys.exit("Use Python 3.12 or later")
    sys.exit(main())
