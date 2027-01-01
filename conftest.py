"""Write an agent-friendly summary (REPORT.md / report.json) after every pytest run.

Requirements: OG-DOC-002.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_REPORT_TOOL = Path(__file__).resolve().parent / "tools" / "test_report.py"


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):  # noqa: ARG001
    junit = Path(session.config.rootpath) / "test-reports" / "junit.xml"
    if not junit.exists() or not _REPORT_TOOL.exists():
        return
    spec = importlib.util.spec_from_file_location("orca_test_report", _REPORT_TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.write_reports([junit], title="Orca Adventure Pygame port test report")
