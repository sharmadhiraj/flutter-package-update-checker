from __future__ import annotations

import argparse
import os
import sys

from flutter_package_update_checker import report
from flutter_package_update_checker.checker import PubspecError, check_all, load_dependencies


def resolve_pubspec_path(project: str) -> str:
    if project.endswith("pubspec.yaml"):
        return project
    return os.path.join(project, "pubspec.yaml")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="flutter-package-update-checker",
        description="Check which pubspec.yaml dependencies have a newer version on pub.dev.",
    )
    parser.add_argument("project", nargs="?", default=os.getcwd(), help="Flutter project folder or pubspec.yaml path (default: current folder)")
    parser.add_argument("--no-dev", action="store_true", help="skip dev_dependencies")
    parser.add_argument("--ignore", default="", help="comma separated package names to skip")
    parser.add_argument("--json", action="store_true", help="print JSON instead of a table")
    parser.add_argument("--fail-on-outdated", action="store_true", help="exit with code 1 when any package is outdated")
    parser.add_argument("--no-color", action="store_true", help="disable colored output")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        project, dependencies = load_dependencies(resolve_pubspec_path(args.project), include_dev=not args.no_dev)
    except PubspecError as error:
        print(error, file=sys.stderr)
        return 2
    ignore = [name.strip() for name in args.ignore.split(",") if name.strip()]
    results = check_all(dependencies, ignore=ignore)
    if args.json:
        print(report.format_json(project, results))
    else:
        print(f"Project: {project}")
        print(report.format_table(results, report.use_color(args.no_color)))
        print(f"\n{report.format_summary(results)}")
    if args.fail_on_outdated and any(report.is_outdated(r) for r in results):
        return 1
    return 0
