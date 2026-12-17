"""Check a deliberately small book outline. Emit Pandoc defaults only on success."""
import json
import re
import sys
from pathlib import Path


def outline(folder):
    index = folder / "Order.md"
    chapters = folder / "chapters"
    if index.is_symlink() or chapters.is_symlink() or not chapters.is_dir():
        raise ValueError("Use a regular Order.md and a real chapters/ directory.")
    files = {}
    for path in sorted(chapters.iterdir()):
        if path.is_symlink() or path.is_dir():
            raise ValueError(f"No links or subfolders allowed: {path.name!r}")
        if path.suffix.lower() != ".md":
            continue
        if (not path.is_file() or path.suffix != ".md" or
                not re.fullmatch(r"[\w][\w .-]*", path.stem)):
            raise ValueError(f"Unsupported chapter name or type: {path.name!r}")
        files[path.stem] = path

    problems = []
    order = {}
    for line, raw in enumerate(index.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not raw.strip():
            continue
        entry = re.fullmatch(r"!\[\[chapters/([\w][\w .-]*?)\]\]", raw.strip())
        if not entry:
            problems.append(f"Order.md:{line} expected ![[chapters/Title]]")
            continue
        name = entry[1]
        if name not in files:
            problems.append(f"Order.md:{line} missing chapter {name!r}")
        elif name in order:
            problems.append(f"Order.md:{line} repeated {name!r} from line {order[name]}")
        else:
            order[name] = line
    for name, path in files.items():
        if name not in order:
            problems.append(f"Unlisted chapter: {name!r}")
        if not path.read_text(encoding="utf-8-sig").strip():
            problems.append(f"Empty chapter: {name!r}")
    if not order:
        problems.append("No chapters selected.")
    if problems:
        raise ValueError("\n".join(problems))
    return ["chapters/" + files[name].name for name in order]


def main():
    try:
        paths = outline(Path.cwd())
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    print("input-files: " + json.dumps(paths, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
