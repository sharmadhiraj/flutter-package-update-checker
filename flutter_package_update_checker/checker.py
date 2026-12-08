from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from enum import Enum
from typing import Optional

import requests
import yaml
from packaging.version import InvalidVersion, Version
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from flutter_package_update_checker.constraint import parse_constraint

PUB_API = "https://pub.dev/api/packages/"
SECTIONS = {"dependencies": False, "dev_dependencies": True}


class Status(str, Enum):
    UP_TO_DATE = "up to date"
    IN_RANGE = "update in range"
    OUT_OF_RANGE = "update needs pubspec change"
    SKIPPED = "skipped"
    ERROR = "error"


@dataclass(frozen=True)
class Dependency:
    name: str
    constraint: object
    dev: bool


@dataclass(frozen=True)
class Result:
    name: str
    constraint: str
    latest: Optional[str]
    status: Status
    note: str = ""
    dev: bool = False

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "constraint": self.constraint,
            "latest": self.latest,
            "status": self.status.value,
            "note": self.note,
            "dev": self.dev,
        }


class PubspecError(Exception):
    pass


def load_dependencies(pubspec_path: str, include_dev: bool = True):
    try:
        with open(pubspec_path, "r", encoding="utf-8") as file:
            data = yaml.safe_load(file)
    except (OSError, yaml.YAMLError) as error:
        raise PubspecError(f"Cannot read {pubspec_path}: {error}")
    if not isinstance(data, dict):
        raise PubspecError(f"{pubspec_path} is not a pubspec")
    dependencies = []
    for section, dev in SECTIONS.items():
        if dev and not include_dev:
            continue
        for name, constraint in (data.get(section) or {}).items():
            dependencies.append(Dependency(name, constraint, dev))
    return data.get("name", "unknown"), dependencies


def skip_reason(constraint) -> Optional[str]:
    if constraint is None:
        return "any version"
    if isinstance(constraint, str):
        return None
    if isinstance(constraint, dict):
        if "sdk" in constraint:
            return "sdk"
        for kind in ("git", "path"):
            if kind in constraint:
                return f"{kind} dependency"
        hosted = constraint.get("hosted")
        if hosted:
            return "custom hosted dependency"
    return "non-hosted dependency"


def build_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=0.5, status_forcelist=(429, 500, 502, 503, 504))
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def fetch_package(session: requests.Session, name: str) -> dict:
    response = session.get(PUB_API + name, timeout=10)
    if response.status_code == 404:
        raise LookupError("not found on pub.dev")
    response.raise_for_status()
    return response.json()


def classify(constraint_text: str, latest_text: str) -> Status:
    try:
        latest = Version(latest_text)
    except InvalidVersion:
        return Status.ERROR
    constraint = parse_constraint(constraint_text)
    if constraint is None:
        return Status.SKIPPED
    if constraint.lower is not None and latest <= constraint.lower:
        return Status.UP_TO_DATE
    if constraint.allows(latest):
        return Status.IN_RANGE
    return Status.OUT_OF_RANGE


def check_dependency(session, dependency: Dependency) -> Result:
    constraint_text = dependency.constraint if isinstance(dependency.constraint, str) else ""
    reason = skip_reason(dependency.constraint)
    if reason:
        return Result(dependency.name, constraint_text or "-", None, Status.SKIPPED, reason, dependency.dev)
    try:
        package = fetch_package(session, dependency.name)
        latest = package["latest"]["version"]
    except LookupError as error:
        return Result(dependency.name, constraint_text, None, Status.ERROR, str(error), dependency.dev)
    except (requests.RequestException, KeyError, ValueError) as error:
        return Result(dependency.name, constraint_text, None, Status.ERROR, f"lookup failed: {error}", dependency.dev)
    status = classify(constraint_text, latest)
    note = "discontinued" if package.get("isDiscontinued") else ""
    if status is Status.SKIPPED:
        note = note or "unreadable version constraint"
    return Result(dependency.name, constraint_text, latest, status, note, dependency.dev)


def check_all(dependencies, ignore=(), workers: int = 8, session=None):
    session = session or build_session()
    ignored = set(ignore)
    wanted = [d for d in dependencies if d.name not in ignored and skip_reason(d.constraint) != "sdk"]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda d: check_dependency(session, d), wanted))
    order = [Status.OUT_OF_RANGE, Status.IN_RANGE, Status.ERROR, Status.SKIPPED, Status.UP_TO_DATE]
    return sorted(results, key=lambda r: (order.index(r.status), r.name))
