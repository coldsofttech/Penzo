"""Checks that an installed penzo wheel loads and works. The release build runs it on each wheel.

It does not repeat the unit tests, which pull requests already run on the source. It proves what
they cannot: the compiled binary for this platform and Python version imports, reports the version
it was built as, and creates and signs in to a family in a throwaway data folder.

Usage: ``python scripts/wheel_smoke.py [--compiled]``. With ``--compiled`` it fails when the
loaded package is plain Python instead of the compiled binary.
"""

from __future__ import annotations

import sys


def _fail(message: str) -> int:
    print(f"FAIL: {message}", file=sys.stderr)
    return 1


def _main() -> int:
    import importlib.metadata
    import secrets
    import tempfile
    from datetime import date

    import penzo
    from penzo.families import InvalidCredentialsError

    # Nuitka modules report __file__ as penzo/__init__.py, so check the loader instead.
    loader = type(penzo.__spec__.loader).__name__
    compiled = "nuitka" in loader.lower() or "Extension" in loader
    print(f"penzo {penzo.__version__} from {penzo.__file__} (loader: {loader})")
    if "--compiled" in sys.argv and not compiled:
        return _fail("the loaded package is not the compiled build")

    installed = importlib.metadata.version("penzo")
    if installed != penzo.__version__:
        return _fail(f"metadata says {installed}, the package says {penzo.__version__}")

    password = secrets.token_urlsafe(24)
    with tempfile.TemporaryDirectory() as folder, penzo.client(folder) as app:
        app.families.create("Smoke", password, "Ada", date(1990, 1, 1))
        with app.families.login("smoke", password) as session:
            if session.family.name != "Smoke":
                return _fail(f"expected the family Smoke, got {session.family!r}")
        try:
            app.families.login("smoke", password + "x")
        except InvalidCredentialsError:
            pass
        else:
            return _fail("a wrong password was accepted")

    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(_main())
