#!/usr/bin/env python3
"""List the roadmap.

A roadmap row is one file docs/roadmap/<id>.md. Two branches that each add
or delete a row change different files, so Git merges them without a
conflict. `make roadmap` prints the rows as one table.
"""

import re
import sys
from pathlib import Path

ID_LINE = re.compile(r"^id:\s*[\"']?([^\"'#\s]+)")
FRONT_KEY = re.compile(r"^([A-Za-z_]+):(.*)$")


def repo_root(start):
    current = Path(start).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "docs").is_dir():
            return candidate
    return current


def front(text):
    """The frontmatter keys of a roadmap file as a dict."""
    lines = text.split("\n")
    found = {}
    if not lines or lines[0].strip() != "---":
        return found
    for line in lines[1:]:
        if line.strip() == "---":
            break
        match = FRONT_KEY.match(line)
        if match:
            found[match.group(1)] = match.group(2).strip().strip("'\"")
    return found


def rows(root):
    """Each roadmap file as id, kind, title, and proposals, in the order of the ids."""
    folder = root / "docs" / "roadmap"
    found = []
    for path in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        data = front(path.read_text(encoding="utf-8"))
        if "id" in data:
            found.append(data)
    return found


def table(found):
    lines = ["| Id | Kind | Title | Proposals |", "| --- | --- | --- | --- |"]
    for row in found:
        proposals = row.get("proposals", "[]").strip("[]").replace(",", " ").split()
        lines.append(
            f"| {row['id']} | {row.get('kind', '')} | {row.get('title', '')} | {' '.join(proposals)} |"
        )
    return "\n".join(lines)


def main(argv):
    if len(argv) > 1:
        print("usage: roadmap.py", file=sys.stderr)
        return 2
    print(table(rows(repo_root(Path.cwd()))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
