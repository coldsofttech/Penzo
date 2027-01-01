"""Add-on contract: Pro packages register under the penzo.addons entry-point group."""

from __future__ import annotations

from ._contracts._contract import Addon
from ._guide_folders import set_guides_folder
from ._sharing import SharedServer, SharingHost, set_sharing_host, sharing_host

__all__ = [
    "Addon",
    "SharedServer",
    "SharingHost",
    "set_guides_folder",
    "set_sharing_host",
    "sharing_host",
]
