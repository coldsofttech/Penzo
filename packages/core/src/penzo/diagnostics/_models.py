from __future__ import annotations

from dataclasses import dataclass

__all__ = ["Diagnostics", "DiagnosticsCheck", "ThirdPartyLicense"]


@dataclass(frozen=True)
class DiagnosticsCheck:
    """One thing that was checked, and what was found."""

    name: str
    ok: bool
    detail: str


@dataclass(frozen=True)
class Diagnostics:
    """Versions, plan and health of this installation.

    It holds no financial data, names, dates of birth or folder paths.
    """

    penzo_version: str
    python_version: str
    system: str
    webview2_version: str | None
    schema_version: str | None
    plan: str
    license_status: str | None
    addons: tuple[str, ...]
    checks: tuple[DiagnosticsCheck, ...]

    @property
    def text(self) -> str:
        """The report as plain text, to copy or save."""
        lines = [
            f"Penzo: {self.penzo_version}",
            f"Python: {self.python_version}",
            f"System: {self.system}",
            f"WebView2: {self.webview2_version or 'not found'}",
            f"Database version: {self.schema_version or 'unknown'}",
            f"Plan: {self.plan}",
            f"Licence status: {self.license_status or 'none'}",
            f"Add-ons: {', '.join(self.addons) or 'none'}",
        ]
        for check in self.checks:
            lines.append(f"Check {check.name}: {'OK' if check.ok else 'FAILED'} - {check.detail}")
        return "\n".join(lines)


@dataclass(frozen=True)
class ThirdPartyLicense:
    """An installed package Penzo depends on, and its licence."""

    name: str
    version: str
    license: str
    text: str
