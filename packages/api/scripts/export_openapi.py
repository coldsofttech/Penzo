#!/usr/bin/env python3
"""Write the OpenAPI document to packages/api/docs/openapi.json.

The pre-commit hook runs this, and CI fails when it changes the file, so the committed contract
always matches the code.
Usage: uv run python packages/api/scripts/export_openapi.py
"""

import json
import os
from pathlib import Path

_OUTPUT = Path(__file__).resolve().parent.parent / "docs" / "openapi.json"


def _main() -> None:
    # The contract does not depend on settings; avoid needing an API key to build the app.
    os.environ["PENZO_API_AUTH_MODE"] = "none"

    from penzo_api.main import create_app

    spec = create_app().openapi()
    _OUTPUT.write_text(
        json.dumps(spec, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Wrote {_OUTPUT}")


if __name__ == "__main__":
    _main()
