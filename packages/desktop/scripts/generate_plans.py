"""Fills the Free values in pages/plans.json and copies the file into the desktop UI."""

from __future__ import annotations

import json
from pathlib import Path

_ROOT = Path(__file__).parents[3]
_SOURCE = _ROOT / "pages" / "plans.json"
_COPY = _ROOT / "packages/desktop/src/penzo_desktop/ui/src/config/plans.json"


def _render() -> str:
    from penzo.licensing._plans import _compare

    data = json.loads(_SOURCE.read_text(encoding="utf-8"))
    # No add-ons: Pro counts from this machine must never reach the public file.
    data["values"] = _compare([])
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main() -> None:
    """Write the source and its copy."""
    text = _render()
    for path in (_SOURCE, _COPY):
        path.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
