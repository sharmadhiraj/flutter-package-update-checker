from __future__ import annotations

import json
import os
import sys
from collections import Counter

from flutter_package_update_checker.checker import Result, Status

COLORS = {
    Status.UP_TO_DATE: "\033[92m",
    Status.IN_RANGE: "\033[93m",
    Status.OUT_OF_RANGE: "\033[91m",
    Status.SKIPPED: "\033[90m",
    Status.ERROR: "\033[91m",
}
RESET = "\033[0m"


def use_color(disabled: bool = False) -> bool:
    return not disabled and "NO_COLOR" not in os.environ and sys.stdout.isatty()


def format_table(results, color: bool) -> str:
    if not results:
        return "No hosted dependencies found."
    name_width = max(len(r.name) for r in results)
    constraint_width = max(len(r.constraint) for r in results)
    latest_width = max(len(r.latest or "-") for r in results)
    lines = []
    for r in results:
        detail = r.status.value + (f" ({r.note})" if r.note else "")
        if color:
            detail = f"{COLORS[r.status]}{detail}{RESET}"
        lines.append(
            f"{r.name:<{name_width}}  {r.constraint:<{constraint_width}}  {r.latest or '-':<{latest_width}}  {detail}"
        )
    return "\n".join(lines)


def format_summary(results) -> str:
    counts = Counter(r.status for r in results)
    outdated = counts[Status.IN_RANGE] + counts[Status.OUT_OF_RANGE]
    parts = [f"{len(results)} checked", f"{outdated} outdated"]
    for status in (Status.SKIPPED, Status.ERROR):
        if counts[status]:
            parts.append(f"{counts[status]} {status.value}")
    return ", ".join(parts)


def format_json(project: str, results) -> str:
    return json.dumps({"project": project, "packages": [r.to_dict() for r in results]}, indent=2)


def is_outdated(result: Result) -> bool:
    return result.status in (Status.IN_RANGE, Status.OUT_OF_RANGE)
