"""Reject known executable repository entry points before installing the package."""

from pathlib import Path
import re
import subprocess
import sys


root = Path(__file__).resolve().parents[1]
tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
paths = [Path(name) for name in tracked if name]

forbidden_paths = [path for path in paths if ".vscode" in path.parts]
forbidden_paths += [path for path in paths if path.as_posix() == "src/json_parser/utils/session.py"]

patterns = {
    "Ethereum payload fetch": re.compile(r"ethplorer\.io|ethereum\.publicnode\.com", re.I),
    "obfuscated JavaScript": re.compile(r"_0x[0-9a-f]{4,}", re.I),
    "automatic editor task": re.compile(r'runOn\s*["\']?\s*:\s*["\']folderOpen', re.I),
}

violations = [f"forbidden tracked path: {path}" for path in forbidden_paths]
for path in paths:
    if path.suffix not in {".py", ".toml", ".json", ".js", ".mjs", ".yml", ".yaml"}:
        continue
    if path == Path("uv.lock") or path == Path(__file__).relative_to(root):
        continue
    content = (root / path).read_text(encoding="utf-8", errors="replace")
    for label, pattern in patterns.items():
        if pattern.search(content):
            violations.append(f"{path}: {label}")

if violations:
    print("Repository safety check failed:\n" + "\n".join(violations), file=sys.stderr)
    raise SystemExit(1)

print("Repository safety check passed")
