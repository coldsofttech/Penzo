"""Windows file properties (Explorer > Properties > Details) of an executable."""

import re
from typing import Any


def build(info: Any, description: str) -> Any:
    """Windows file properties (Explorer > Properties > Details) built from the project metadata."""
    from PyInstaller.utils.win32.versioninfo import (
        FixedFileInfo,
        StringFileInfo,
        StringStruct,
        StringTable,
        VarFileInfo,
        VarStruct,
        VSVersionInfo,
    )

    __version__, TITLE = info.version, info.title

    numbers = [int(n) for n in re.findall(r"\d+", __version__)[:4]]
    version = tuple(numbers + [0] * (4 - len(numbers)))
    publisher = info.publisher
    strings = {
        "CompanyName": publisher,
        "FileDescription": description,
        "FileVersion": __version__,
        "ProductName": TITLE,
        "ProductVersion": __version__,
        "LegalCopyright": f"Apache License 2.0. {publisher}".strip(),
    }
    return VSVersionInfo(
        ffi=FixedFileInfo(
            filevers=version,
            prodvers=version,
            mask=0x3F,
            flags=0x0,
            OS=0x40004,
            fileType=0x1,
            subtype=0x0,
            date=(0, 0),
        ),
        kids=[
            StringFileInfo(
                [StringTable("040904B0", [StringStruct(k, v) for k, v in strings.items()])]
            ),
            VarFileInfo([VarStruct("Translation", [1033, 1200])]),
        ],
    )
