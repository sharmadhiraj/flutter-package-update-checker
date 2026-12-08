import pytest
from packaging.version import Version

from flutter_package_update_checker.constraint import parse_constraint
from flutter_package_update_checker.checker import Status, classify


@pytest.mark.parametrize("text,version,allowed", [
    ("^1.2.0", "1.9.0", True),
    ("^1.2.0", "2.0.0", False),
    ("^0.1.2", "0.1.9", True),
    ("^0.1.2", "0.2.0", False),
    ("^0.0.3", "0.0.4", False),
    ("1.0.0", "1.0.1", False),
    (">=2.0.0 <3.0.0", "2.5.0", True),
    (">=2.0.0 <3.0.0", "3.0.0", False),
])
def test_allows(text, version, allowed):
    assert parse_constraint(text).allows(Version(version)) is allowed


def test_any_and_garbage_have_no_constraint():
    assert parse_constraint("any") is None
    assert parse_constraint("^nope") is None


@pytest.mark.parametrize("constraint,latest,status", [
    ("^1.2.0", "1.2.0", Status.UP_TO_DATE),
    ("^1.2.0", "1.9.0", Status.IN_RANGE),
    ("^1.2.0", "2.0.0", Status.OUT_OF_RANGE),
    ("1.0.0", "1.0.1", Status.OUT_OF_RANGE),
    ("1.0.0", "1.0.0", Status.UP_TO_DATE),
    ("any", "1.0.0", Status.SKIPPED),
])
def test_classify(constraint, latest, status):
    assert classify(constraint, latest) is status
