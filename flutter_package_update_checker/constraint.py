from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from packaging.version import InvalidVersion, Version

_CARET = re.compile(r"^\^\s*(\S+)$")
_BOUND = re.compile(r"^(>=|>|<=|<|==)?\s*(\S+)$")


@dataclass(frozen=True)
class Constraint:
    lower: Optional[Version]
    upper: Optional[Version]
    upper_inclusive: bool = False

    def allows(self, version: Version) -> bool:
        if self.lower is not None and version < self.lower:
            return False
        if self.upper is None:
            return True
        return version <= self.upper if self.upper_inclusive else version < self.upper


def next_breaking(version: Version) -> Version:
    major, minor, micro = (list(version.release) + [0, 0, 0])[:3]
    if major > 0:
        return Version(f"{major + 1}.0.0")
    if minor > 0:
        return Version(f"0.{minor + 1}.0")
    return Version(f"0.0.{micro + 1}")


def parse_constraint(text: str) -> Optional[Constraint]:
    """Returns None for "any" or a constraint that cannot be read."""
    text = text.strip()
    if text in ("", "any"):
        return None
    try:
        caret = _CARET.match(text)
        if caret:
            lower = Version(caret.group(1))
            return Constraint(lower, next_breaking(lower))
        lower = upper = None
        upper_inclusive = False
        parts = text.split()
        if len(parts) == 1 and not parts[0].startswith(("<", ">", "=")):
            pinned = Version(parts[0])
            return Constraint(pinned, pinned, upper_inclusive=True)
        for part in re.findall(r"(?:>=|<=|==|>|<)?\s*[^\s<>=]+", text):
            match = _BOUND.match(part.strip())
            if not match:
                return None
            operator, value = match.groups()
            version = Version(value)
            if operator in (">=", ">"):
                lower = version
            elif operator in ("<", "<="):
                upper, upper_inclusive = version, operator == "<="
            else:
                lower, upper, upper_inclusive = version, version, True
        return Constraint(lower, upper, upper_inclusive)
    except InvalidVersion:
        return None
