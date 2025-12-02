#!/usr/bin/env python
"""Run targeted unit test suites."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEST_TARGETS = [
    ROOT / "tests" / "unit" / "dashboard" / "test_host_form.py",
    ROOT / "tests" / "unit" / "tables" / "test_models.py",
    ROOT / "tests" / "unit" / "orders" / "test_models.py",
    ROOT / "tests" / "unit" / "authentication" / "test_views.py",
    ROOT / "tests" / "unit" / "config" / "test_config_parser.py",
]

PYTEST_CMD = [sys.executable, "-m", "pytest"] + [str(target) for target in TEST_TARGETS]


def main():
    """Run the targeted tests."""
    try:
        completed = subprocess.run(PYTEST_CMD, cwd=ROOT, check=False)
        sys.exit(completed.returncode)
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
