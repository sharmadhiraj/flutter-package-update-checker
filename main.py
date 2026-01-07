#!/usr/bin/env python3

import os
import sys

import requests
import yaml
from packaging.version import Version

session = requests.Session()


def print_green(msg):
    print('\033[92m' + msg + '\033[0m')


def print_red(msg):
    print('\033[91m' + msg + '\033[0m')


def print_orange(msg):
    print('\033[93m' + msg + '\033[0m')


def resolve_pubspec_path():
    if len(sys.argv) > 1:
        path = sys.argv[1]
        if not path.endswith("pubspec.yaml"):
            path = path.rstrip("/\\") + "/pubspec.yaml"
        return path
    return os.path.join(os.getcwd(), "pubspec.yaml")


def load_dependencies(pubspec_path):
    try:
        with open(pubspec_path, "r") as f:
            data = yaml.safe_load(f)
        print(f"Project: {data.get('name', 'unknown')}")
        return {
            **data.get("dependencies", {}),
            **data.get("dev_dependencies", {}),
        }
    except (OSError, KeyError) as e:
        print_red(f"Error reading {pubspec_path}: {e}")
        sys.exit(1)


def fetch_latest_version(package):
    print(f"Checking {package}...")
    try:
        r = session.get(f"https://pub.dev/api/packages/{package}", timeout=10)
        r.raise_for_status()
        return r.json()['latest']['version']
    except requests.RequestException as e:
        print_red(f"Failed to fetch {package}: {e}")
        return None


def is_simple_version(version):
    return isinstance(version, str) and version != "any" and all(c not in version for c in "<>=~ ")


def compare_versions(package, current, latest):
    current = current.lstrip("^")
    latest = latest.lstrip("^")
    try:
        if Version(current) == Version(latest):
            print_green(f"{package} is up to date ({current})")
        else:
            print_orange(f"{package} update available: {current} → {latest}")
    except Exception as e:
        print_red(f"Skipping {package} (invalid version: {e})")


def check_package_update(package, version):
    latest = fetch_latest_version(package)
    if latest is None:
        return
    if not is_simple_version(version):
        print_orange(f"{package} skipped (non-hosted or complex version: '{version}')")
        return
    compare_versions(package, version, latest)

def main():
    path = resolve_pubspec_path()
    packages = load_dependencies(path)
    packages.pop("flutter", None)
    for package, version in packages.items():
        if not isinstance(version, str):
            print_red(f"Skipping {package} (non-hosted dependency)")
            continue
        check_package_update(package, version)


if __name__ == "__main__":
    main()
