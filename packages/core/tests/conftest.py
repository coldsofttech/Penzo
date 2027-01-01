"""Prints how many sample statement rows needed no correction, for each bank and account type."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from _pytest.terminal import TerminalReporter


def pytest_terminal_summary(terminalreporter: TerminalReporter) -> None:
    # Reports carry the figures back from parallel workers.
    scores = sorted(
        value
        for reports in terminalreporter.stats.values()
        for report in reports
        if getattr(report, "when", None) == "call"
        for key, value in report.user_properties
        if key == "accuracy"
    )
    if not scores:
        return
    terminalreporter.section("rows needing no correction")
    for profile, matched, total in scores:
        terminalreporter.line(f"{profile:32} {matched / max(total, 1):7.2%}  {matched}/{total}")
    matched, total = (sum(score[i] for score in scores) for i in (1, 2))
    terminalreporter.line(f"{'all':32} {matched / max(total, 1):7.2%}  {matched}/{total}")
