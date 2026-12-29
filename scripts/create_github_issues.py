"""Create the GitHub issues that `docs/ROADMAP.md` lists and GitHub does not have yet.

The roadmap is the only source. This script holds no task descriptions of its own: an earlier
version carried a full copy of every issue, and that copy went out of date.

It only ever creates issues. It does not edit, close or reopen any. A task counts as existing when
an issue title starts with its identifier, for example `[IMPL-007]`, so a changed title does not
lead to a duplicate. Completed tasks and tasks marked "Part of" another task are left out.

Requires the GitHub CLI (`gh`), logged in.

Usage:
    python scripts/create_github_issues.py             # show what is missing, change nothing
    python scripts/create_github_issues.py --create    # create the missing issues
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

ROADMAP = Path(__file__).resolve().parent.parent / "docs" / "ROADMAP.md"

IDENTIFIER = r"(?:REF-TASK|IMPL)-\d+[a-z]?"
# `- [ ] **[REF-TASK-0001] Title** text` or `- [ ] **`[IMPL-001]`** Title — text`
ENTRY = re.compile(rf"^- \[(?P<done>[ x])\] \*\*`?\[(?P<id>{IDENTIFIER})\]`?(?P<rest>.*)$")
# also matches `[SPIKE → REF-TASK-0005] Title`
ISSUE_TITLE = re.compile(rf"^\[[^\]]*?({IDENTIFIER})\]")
PART_OF = re.compile(r"\*Part of (?:REF-TASK|IMPL)-")
ISSUE_LIMIT = 5000
TITLE_LIMIT = 200


@dataclass(frozen=True)
class Task:
    """One unfinished roadmap entry."""

    identifier: str
    title: str
    section: str
    text: str


def split_title(rest: str) -> tuple[str, str]:
    """Split the text after the identifier into a title and the remaining description."""
    if rest.startswith("**"):  # IMPL form: the bold part ends right after the identifier
        title, _, text = rest[2:].strip().partition(" — ")
    else:
        title, _, text = rest.strip().partition("**")
    return title.strip().rstrip("."), text.strip().removeprefix("—").strip()


def read_tasks(roadmap: str) -> list[Task]:
    """Return the unfinished tasks that need an issue of their own, in roadmap order."""
    tasks: list[Task] = []
    section = ""
    lines = roadmap.splitlines()
    for number, line in enumerate(lines):
        if line.startswith("## "):
            section = line[3:].strip().removeprefix("Milestone: ")
        match = ENTRY.match(line)
        if match is None or match["done"] == "x":
            continue
        details = []
        for following in lines[number + 1 :]:
            if not following.startswith("  "):
                break
            details.append(following[2:])
        if PART_OF.search("\n".join([line, *details])):
            continue
        title, text = split_title(match["rest"])
        if len(title) > TITLE_LIMIT:  # an entry without a separate title
            title, text = title[:TITLE_LIMIT].rsplit(" ", 1)[0] + "…", match["rest"].strip("* ")
        body = "\n".join([text, *details]).strip()
        tasks.append(Task(match["id"], title, section, body))
    identifiers = [task.identifier for task in tasks]
    repeated = sorted({i for i in identifiers if identifiers.count(i) > 1})
    if repeated:
        raise ValueError(f"listed more than once in the roadmap: {', '.join(repeated)}")
    return tasks


def gh(*arguments: str, stdin: str | None = None) -> str:
    """Run the GitHub CLI and return its output."""
    result = subprocess.run(
        ["gh", *arguments], input=stdin, capture_output=True, encoding="utf-8", check=False
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return result.stdout.strip()


def existing_identifiers() -> set[str]:
    """Return the identifiers of all issues, open and closed."""
    output = gh("issue", "list", "--state", "all", "--limit", str(ISSUE_LIMIT), "--json", "title")
    titles = [issue["title"] for issue in json.loads(output)]
    if len(titles) >= ISSUE_LIMIT:
        raise RuntimeError("too many issues to be sure that none is missed; raise ISSUE_LIMIT")
    return {match[1] for title in titles if (match := ISSUE_TITLE.match(title))}


def open_milestones() -> set[str]:
    """Return the titles of the open milestones."""
    output = gh("api", "--paginate", "repos/{owner}/{repo}/milestones", "--jq", ".[].title")
    return set(output.splitlines())


def create(task: Task, milestones: set[str]) -> str:
    """Create one issue and return its address."""
    label = "implementation" if task.identifier.startswith("IMPL") else "documentation"
    body = (
        f"{task.text}\n\n---\n\nCreated from `docs/ROADMAP.md`, section *{task.section}*. "
        "The contracts in `docs/03-technical-contracts/` decide how it works.\n"
    )
    arguments = ["issue", "create", "--title", f"[{task.identifier}] {task.title}"]
    arguments += ["--label", label, "--body-file", "-"]
    if task.section in milestones:
        arguments += ["--milestone", task.section]
    return gh(*arguments, stdin=body)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument(
        "--create", action="store_true", help="create the missing issues instead of listing them"
    )
    arguments = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    try:
        tasks = read_tasks(ROADMAP.read_text(encoding="utf-8"))
        existing = existing_identifiers()
        missing = [task for task in tasks if task.identifier not in existing]
        print(f"{len(tasks)} unfinished tasks in the roadmap, {len(missing)} without an issue.")
        for task in missing:
            print(f"  [{task.identifier}] {task.title}")
        if not missing:
            return 0
        if not arguments.create:
            print("Nothing was created. Use --create to create these issues.")
            return 0
        milestones = open_milestones()
        for task in missing:
            print(f"  created {create(task, milestones)}")
            time.sleep(1)  # stay below the GitHub limit on creating content
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
