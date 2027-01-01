"""Writing small PDF statements for tests, so none is kept in the repository."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

import pytest
from cryptography.hazmat.decrepit.ciphers.algorithms import ARC4
from cryptography.hazmat.primitives.ciphers import Cipher

if TYPE_CHECKING:
    from collections.abc import Callable

    from penzo.accounts import Account
    from penzo.families import FamilySession

_ID = bytes(16)

# The file key, /O and /U of the standard 40-bit PDF encryption (ISO 32000, algorithms 2 to 4) for
# each password a test locks a file with. They are worked out once, so no code here hashes one.
_LOCKS = {
    "secret": (
        "773b323c0c",
        "e5a8d2687bd9d0cff946b7ac55f51081dcf0d116554c4bfcb0a5e446f69ea48a",
        "cc47d063bad276d607098f4e0c59370705e6b1bb3ccfc3792bb2bde08e6dc675",
    ),
    "changed": (
        "a47146a789",
        "cc4ceb75da76fa41e8c34d2f48e4a4c9c141f179e2a585e2437ea0ad9a8f3a9c",
        "981494c6999f8f19560fe6e68a80cac49ad225913781fa388a5db8cb5991e053",
    ),
}


def _rc4(key: bytes, data: bytes) -> bytes:
    return Cipher(ARC4(key), mode=None).encryptor().update(data)


def _md5(data: bytes) -> bytes:
    return hashlib.md5(data, usedforsecurity=False).digest()


def _locking(password: str) -> tuple[bytes, bytes]:
    """Return the key and encryption dictionary that lock a file with ``password``."""
    key, owner, user = _LOCKS[password]
    entry = f"<< /Filter /Standard /V 1 /R 2 /P -4 /O <{owner}> /U <{user}> >>"
    return bytes.fromhex(key), entry.encode()


def pdf(*pages: list[tuple[float, float, str]], password: str | None = None) -> bytes:
    """Build a PDF from pages of ``(x, y from the top, text)`` in 9 point Helvetica."""
    key, lock = _locking(password) if password else (None, None)
    kids = " ".join(f"{4 + i * 2} 0 R" for i in range(len(pages)))
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode(),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    for index, page in enumerate(pages):
        number = 5 + index * 2
        content = "".join(
            f"BT /F1 9 Tf {x} {800 - y} Td ({text}) Tj ET\n" for x, y, text in page
        ).encode("latin-1")
        if key:
            suffix = number.to_bytes(3, "little") + bytes(2)
            content = _rc4(_md5(key + suffix)[:10], content)
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents {number} 0 R "
            "/Resources << /Font << /F1 3 0 R >> >> >>".encode()
        )
        objects.append(b"<< /Length %d >>\nstream\n%s\nendstream" % (len(content), content))
    if lock:
        objects.append(lock)
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    start = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    trailer = f"/Size {len(objects) + 1} /Root 1 0 R"
    if lock:
        trailer += f" /Encrypt {len(objects)} 0 R /ID [<{_ID.hex()}> <{_ID.hex()}>]"
    out += f"trailer\n<< {trailer} >>\nstartxref\n{start}\n%%EOF\n".encode()
    return bytes(out)


def statement(password: str | None = None) -> bytes:
    """Two pages: headings, a wrapped description, a row with no date and dates with no year."""
    headings = [
        (40, "Date"),
        (110, "Description"),
        (330, "Money out"),
        (410, "Money in"),
        (500, "Balance"),
    ]

    def row(y: float, *cells: str) -> list[tuple[float, float, str]]:
        return [(x, y, text) for (x, _), text in zip(headings, cells, strict=False) if text]

    first = [
        (40, 40, "Example Bank"),
        (40, 60, "Statement date 5 January 2026"),
        *row(100, *(name for _, name in headings)),
        *row(115, "30 Dec", "CARD PAYMENT COFFEE", "3.50", "", "996.50"),
        *row(127, "", "HIGH STREET"),
        *row(139, "", "BUS FARE", "2.00", "", "994.50"),
    ]
    second = [
        *row(60, *(name for _, name in headings)),
        *row(75, "2 Jan", "SALARY", "", "1,200.00", "2,194.50"),
        (40, 300, "Example Bank is a made-up bank."),
    ]
    return pdf(first, second, password=password)


@pytest.fixture
def make_pdf() -> Callable[..., bytes]:
    return pdf


@pytest.fixture
def make_statement() -> Callable[..., bytes]:
    return statement


@pytest.fixture
def account(session: FamilySession) -> Account:
    return session.accounts.create("Main", "current", "GBP", institution="Monzo", country="GB")
