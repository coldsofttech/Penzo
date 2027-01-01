"""No package of Penzo depends on an analytics or crash-reporting service."""

from __future__ import annotations

import tomllib
from pathlib import Path

_TRACKERS = ("sentry", "posthog", "mixpanel", "segment", "amplitude", "datadog", "bugsnag",
             "rollbar", "newrelic", "opentelemetry", "analytics", "gtag")  # fmt: skip
_PACKAGES = Path(__file__).parents[4]


def test_no_tracking_dependency() -> None:
    import json

    found: list[str] = []
    for path in _PACKAGES.glob("*/pyproject.toml"):
        project = tomllib.loads(path.read_text("utf-8"))["project"]
        found += project.get("dependencies", [])
    page = _PACKAGES / "desktop/src/penzo_desktop/ui/package.json"
    found += json.loads(page.read_text("utf-8")).get("dependencies", {})

    assert found
    assert [each for each in found if any(name in each.lower() for name in _TRACKERS)] == []
