import json
import os

import pytest

from flutter_package_update_checker import checker, cli

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


def load_fixture(name):
    with open(os.path.join(FIXTURES, f"{name}.json")) as file:
        return json.load(file)


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def fake_fetch(session, name):
        if name == "lints":
            return {"latest": {"version": "6.0.0"}, "isDiscontinued": True}
        return load_fixture(name)

    monkeypatch.setattr(checker, "fetch_package", fake_fetch)


def run(capsys, *args):
    code = cli.main([FIXTURES, "--no-color", *args])
    return code, capsys.readouterr().out


def test_table_lists_statuses_and_summary(capsys):
    code, out = run(capsys)
    assert code == 0
    assert "Project: sample_app" in out
    assert "http" in out and "update in range" in out
    assert "lints" in out and "update needs pubspec change (discontinued)" in out
    assert "provider" in out and "up to date" in out
    assert "git dependency" in out and "path dependency" in out
    assert "flutter_test" not in out
    assert "5 checked, 2 outdated, 2 skipped" in out


def test_fail_on_outdated(capsys):
    assert run(capsys, "--fail-on-outdated")[0] == 1
    assert run(capsys, "--fail-on-outdated", "--ignore", "http,lints")[0] == 0


def test_no_dev_skips_dev_dependencies(capsys):
    _, out = run(capsys, "--no-dev")
    assert "lints" not in out


def test_json_output(capsys):
    _, out = run(capsys, "--json")
    data = json.loads(out)
    assert data["project"] == "sample_app"
    assert {p["name"] for p in data["packages"]} == {"http", "provider", "fancy", "local_pkg", "lints"}


def test_missing_pubspec_exits_with_error(capsys, tmp_path):
    assert cli.main([str(tmp_path)]) == 2
    assert "Cannot read" in capsys.readouterr().err
