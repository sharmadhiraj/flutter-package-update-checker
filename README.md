# Flutter Package Update Checker

Check which dependencies in your Flutter project's `pubspec.yaml` have a newer version on pub.dev, without running `flutter pub get`.

<img src="screenshots/screenshot_1.png" alt="Terminal output listing each package with its constraint, latest version and status">

Each package gets one status:

| Status | Meaning |
|---|---|
| up to date | The constraint already points at the latest version. |
| update in range | A newer version exists and your constraint allows it (`flutter pub upgrade` picks it up). |
| update needs pubspec change | The latest version is outside your constraint (for example a new major), so `pubspec.yaml` has to change. |
| skipped | Git, path, custom hosted or `any` dependencies, with the reason shown. |
| error | The package was not found on pub.dev or the lookup failed. |

SDK dependencies such as `flutter` and `flutter_test` are left out. Lookups run concurrently, so large projects finish quickly.

## Install

Python 3.10 or newer.

```
git clone https://github.com/sharmadhiraj/flutter-package-update-checker.git
cd flutter-package-update-checker
pip install -r requirements.txt
```

## Use

Run it from your Flutter project folder, or pass the project path:

```
python main.py
python main.py /path/to/flutter-project
```

Install it as a command with `pipx install .`, then run `flutter-package-update-checker`.

| Option | Effect |
|---|---|
| `--no-dev` | Skip `dev_dependencies`. |
| `--ignore a,b` | Skip the named packages. |
| `--json` | Print JSON instead of a table. |
| `--fail-on-outdated` | Exit with code 1 when any package is outdated, for CI. |
| `--no-color` | Plain output. Color is also off when piped or when `NO_COLOR` is set. |

Exit codes: `0` ok, `1` outdated packages found (with `--fail-on-outdated`), `2` pubspec could not be read.

## Related

This tool only reports. To actually raise the versions in `pubspec.yaml`, use [flutter-package-upgrade-assistant](https://github.com/sharmadhiraj/flutter-package-upgrade-assistant), a Dart script that updates hosted dependencies to the latest on pub.dev with a dry-run preview. Check here first, then apply there.

## Development

```
pip install -r requirements-dev.txt
python -m pytest
python -m pytest -m live
```

The last command also runs the live test against pub.dev.

## Feedback & Contributions

Feedback, suggestions and contributions are welcome. Open an issue or a pull request.

## License

MIT
