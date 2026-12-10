"""Global Rule 1: ds/ and core/ must not import ready-made stacks, queues or heaps."""

import pathlib
import re

BANNED = re.compile(r"^\s*(import|from)\s+(heapq|bisect|collections|queue)\b")


def test_no_banned_imports_in_ds_and_core():
    root = pathlib.Path(__file__).resolve().parent.parent
    problems = []
    for folder in ["ds", "core"]:
        for path in (root / folder).glob("*.py"):
            lines = path.read_text(encoding="utf-8").splitlines()
            for number, line in enumerate(lines, start=1):
                if BANNED.match(line):
                    problems.append(f"{folder}/{path.name}:{number}: {line.strip()}")
    assert problems == [], "Banned imports found:\n" + "\n".join(problems)
