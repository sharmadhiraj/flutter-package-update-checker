# Flutter Package Update Checker

Python CLI that reports which pubspec.yaml dependencies are behind on pub.dev. Read-only.

## Commands

- Install: `pip install -r requirements-dev.txt`
- Tests: `python -m pytest` (live pub.dev test: `python -m pytest -m live`)
- Run: `python main.py [project] [--json] [--fail-on-outdated]`

## Layout

- `flutter_package_update_checker/constraint.py`: pubspec version constraint parsing (caret, pinned, ranges)
- `checker.py`: pubspec loading, pub.dev lookups, status classification
- `report.py`: table, summary and JSON output
- `cli.py`: arguments and exit codes
- `tests/`: unit tests with saved pub.dev fixtures

## Rules

- Python 3.10 or newer, dependencies pinned in `requirements.txt`.
- Tests never hit the network except the `live` marker.
