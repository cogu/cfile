# Test and verification

Use the virtual environment in .venv for running all commands.

Running unit tests:

```bash
python -m unittest discover -v tests "test_*.py"
```

Checking changes with flake:

```bash
flake8 --max-line-length=120 --extend-ignore=D107,D200,D205,D400,D401 src
flake8 --max-line-length=120 --extend-ignore=D101,D102,D107,D200,D205,D400,D401,E402 tests
flake8 --max-line-length=120 --extend-ignore=D107,D200,D205,D400,D401 examples
flake8 --max-line-length=120 --extend-ignore=D107,D200,D205,D400,D401 dev_utils
```

Running pylint:

```bash
pylint src
```

Running type checks with pyrefly:

```bash
./run_pyrefly.sh
```

Validating examples:

```bash
./validate_examples.sh
```

# Changelog

Keep the `[Unreleased]` section in `CHANGELOG.md` updated whenever user-facing features, API changes, or bug fixes are implemented.

## Changelog Formatting
* Wrap lines in changelog file to a maximum of **120 characters** per line.
* Exceptions are allowed where wrapping would break readability.

# Documentation

When adding code examples to the documentation, prefer including code from "examples" instead of adding new code directly.
If an appropriate example is missing from "examples" it's an indication that we should add a new example to "examples/"

## Documentation Formatting

* Wrap prose lines in reStructuredText files (`.rst`) to a maximum of **120 characters** per line.
* Exceptions are allowed where wrapping would break syntax or readability
(for example, reStructuredText tables, fenced code blocks, and lines containing a single long URL).

# About versions

`cfile` uses odd/even minor versioning:

* **Even minor versions** (`0.4.x`, `0.6.x`, `0.8.x`, ...) are **stable tracks**, published to PyPI
  and updated only when patches are needed.
* **Odd minor versions** (`0.3.x`, `0.5.x`, `0.7.x`, ...) are **development tracks**, where active
  feature work happens leading toward the next stable release. Development tracks may introduce
  breaking API changes at any time and are **not** uploaded to PyPI.

* `cfile v0.5.x` is the active development track on `master`, leading toward stable `v0.6.0`.
  Planned work is tracked in [BACKLOG.md](BACKLOG.md).
* `cfile v0.4.x` is the current stable release on PyPI and is only updated if patches are needed.
