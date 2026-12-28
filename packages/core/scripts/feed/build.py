"""Build and sign the feed from the bundled bank profiles.

Usage, from the repository root::

    python packages/core/scripts/feed/build.py OUTPUT [--release 0.2.0]

The private key and its ID are read from ``PENZO_FEED_PRIVATE_KEY`` and ``PENZO_FEED_KEY_ID``.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from base64 import b64decode, b64encode
from pathlib import Path
from typing import TYPE_CHECKING

from penzo._config import _load_table
from penzo.feed._manifest import _CONTEXT, _digest, _read
from penzo.importers._profiles._load import _bundled, _check, _data_dir

if TYPE_CHECKING:
    from collections.abc import Mapping


def _files() -> dict[str, bytes]:
    """Return every bundled profile by ID, with ``\\n`` line endings."""
    folder = _data_dir()
    ids = sorted(p.relative_to(folder).with_suffix("").as_posix() for p in folder.glob("*/*.toml"))
    return {i: (_bundled(i) or b"").replace(b"\r\n", b"\n") for i in ids}


def _row(profile_id: str, data: bytes) -> dict[str, object]:
    import tomllib

    _check(profile_id, data)
    content = tomllib.loads(data.decode("utf-8"))
    return {
        "id": profile_id,
        "name": content["banks"][0],
        "schema": content["schema"],
        "min_penzo": content["min_penzo"],
        "sha256": _digest(data),
        "size": len(data),
    }


def build(
    output: Path,
    private_key: bytes,
    kid: str,
    release: str | None,
    keys: Mapping[str, str] | None = None,
) -> None:
    """Write ``manifest.json``, ``manifest.sig`` and the profiles into ``output``.

    It fails if the key is not one that Penzo trusts, so a feed no app accepts is never built.
    """
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    limits = _load_table("feed.penzo.toml", "feed")
    files = _files()
    manifest = json.dumps(
        {
            "feed": limits["version"],
            "sequence": int(time.time()),
            "profiles": [_row(profile_id, data) for profile_id, data in files.items()],
            "release": release,
        },
        indent=2,
    ).encode()
    signature = Ed25519PrivateKey.from_private_bytes(private_key).sign(_CONTEXT + manifest)
    signed = json.dumps({"kid": kid, "signature": b64encode(signature).decode()}).encode()
    trusted = _load_table("feed.penzo.toml", "keys") if keys is None else keys
    _read(manifest, signed, trusted, limits)

    output.mkdir(parents=True, exist_ok=True)
    (output / "manifest.json").write_bytes(manifest)
    (output / "manifest.sig").write_bytes(signed)
    for profile_id, data in files.items():
        target = output / "profiles" / f"{profile_id}.toml"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def _main() -> None:
    parser = argparse.ArgumentParser(description="Build and sign the feed.")
    parser.add_argument("output", type=Path)
    parser.add_argument("--release", default="", help="the latest release, such as 0.2.0")
    args = parser.parse_args()
    key = b64decode(os.environ["PENZO_FEED_PRIVATE_KEY"].strip(), validate=True)
    build(args.output, key, os.environ["PENZO_FEED_KEY_ID"], args.release.lstrip("v") or None)
    print(f"Feed written to {args.output}")


if __name__ == "__main__":
    _main()
