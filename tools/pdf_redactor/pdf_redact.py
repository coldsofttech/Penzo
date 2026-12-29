# /// script
# requires-python = ">=3.10"
# dependencies = ["pymupdf>=1.24"]
# ///
"""Remove private text from a PDF, deleting it from the file rather than covering it."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pymupdf

# Git ignores this name, so real values are not committed by mistake.
_DEFAULT_VALUES = Path(".private.txt")

_EXAMPLES = """\
examples:
  uv run pdf_redact.py statement.pdf
  uv run pdf_redact.py statement.pdf -f other.private.txt -o masked.pdf
  uv run pdf_redact.py statement.pdf -v "Alex Example" -v "00-00-00"
  uv run pdf_redact.py locked.pdf --ask-password
  uv run pdf_redact.py locked.pdf --password "secret"
  uv run pdf_redact.py statement.pdf -v "YBLUPI-<numbers>-G"

A locked PDF is saved again locked, with the same password, unless --unlocked is given.

The values file is .private.txt in the current folder unless -f or -v is given.
It has one value per line, written as the PDF prints it. Blank lines and lines
starting with # are skipped. Matching ignores case.

<numbers> in a value stands for any run of digits: YBLUPI-<numbers>-G. Such a
pattern also matches across spaces and line breaks.

Exit codes: 0 all clear, 1 a value is still in the output, 2 bad arguments or unreadable input.
Text inside images (scans, logos, barcodes) is not searched.
"""


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=_EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("source", type=Path, help="PDF to redact")
    parser.add_argument(
        "-o", "--output", type=Path, help="where to save (default: <source>_masked.pdf)"
    )
    parser.add_argument(
        "-f", "--values-file", type=Path, help="file of values to remove (default: .private.txt)"
    )
    parser.add_argument(
        "-v",
        "--value",
        action="append",
        default=[],
        help="a value to remove; repeatable (note: your shell may keep it in its history)",
    )
    parser.add_argument(
        "-r", "--replacement", default="XXXX", help="text written in place (default: %(default)s)"
    )
    parser.add_argument(
        "--font-size", type=float, default=7, help="size of the replacement (default: %(default)s)"
    )
    password = parser.add_mutually_exclusive_group()
    password.add_argument(
        "--password",
        help="password of a locked PDF (note: your shell may keep it in its history)",
    )
    password.add_argument("--ask-password", action="store_true", help="prompt for the PDF password")
    parser.add_argument(
        "--unlocked", action="store_true", help="save the output without a password"
    )
    parser.add_argument("--force", action="store_true", help="overwrite the output if it exists")
    return parser


def _values(parser: argparse.ArgumentParser, args: argparse.Namespace) -> list[str]:
    lines: list[str] = list(args.value)
    path = args.values_file
    if path is None and not lines and _DEFAULT_VALUES.is_file():
        path = _DEFAULT_VALUES
    if path:
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as error:
            parser.error(f"cannot read the values file: {error}")
        lines += [line for line in text.splitlines() if not line.lstrip().startswith("#")]
    values = list(dict.fromkeys(line.strip() for line in lines if line.strip()))
    if not values:
        parser.error(f"nothing to remove: add {_DEFAULT_VALUES}, or give --values-file or --value")
    if any(value.casefold() in args.replacement.casefold() for value in values):
        parser.error("the replacement text contains one of the values")
    return values


def _open(
    parser: argparse.ArgumentParser, args: argparse.Namespace
) -> tuple[pymupdf.Document, str | None]:
    """Open the source and return it with the password that unlocked it, if it was locked."""
    import pymupdf

    try:
        doc = pymupdf.open(args.source)
    except (OSError, RuntimeError, ValueError) as error:
        parser.error(f"cannot open the PDF: {error}")
    if not doc.is_pdf:
        parser.error("the source is not a PDF")
    if not doc.needs_pass:
        return doc, None
    password = args.password
    if args.ask_password:
        from getpass import getpass

        password = getpass("PDF password: ")
    if password is None:
        parser.error("the PDF is locked: add --password or --ask-password")
    if not doc.authenticate(password):
        parser.error("wrong password")
    return doc, password


def _save(doc: pymupdf.Document, output: Path, password: str | None) -> None:
    """Save the document, locked with the password when there is one."""
    import pymupdf

    lock = {"encryption": pymupdf.PDF_ENCRYPT_NONE}
    if password is not None:
        lock = {
            "encryption": pymupdf.PDF_ENCRYPT_AES_256,
            "user_pw": password,
            "owner_pw": password,
            "permissions": doc.permissions,
        }
    doc.save(output, garbage=4, deflate=True, **lock)


def _redact(doc: pymupdf.Document, values: list[str], replacement: str, size: float) -> list[int]:
    """Redact every match and return how often each value was found."""
    from _pdf_match import find

    found = [0] * len(values)
    # Puts form fields and comments into the page, so their text is searched too.
    doc.bake()
    for page in doc:
        for index, value in enumerate(values):
            for boxes in find(page, value):
                for position, box in enumerate(boxes):
                    text = "" if position else replacement
                    page.add_redact_annot(box, text=text, fontsize=size)
                found[index] += 1
        page.apply_redactions()
    doc.set_metadata({})
    doc.del_xml_metadata()
    doc.set_toc([])
    for name in doc.embfile_names():
        doc.embfile_del(name)
    return found


def _remaining(path: Path, values: list[str], password: str | None) -> list[int]:
    """Return the positions of values that can still be found in the saved file."""
    import pymupdf
    from _pdf_match import find

    with pymupdf.open(path) as doc:
        if password is not None:
            doc.authenticate(password)
        return [i for i, value in enumerate(values) if any(find(page, value) for page in doc)]


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    output = args.output or args.source.with_name(f"{args.source.stem}_masked.pdf")
    if not args.source.is_file():
        parser.error(f"no such file: {args.source}")
    if output.resolve() == args.source.resolve():
        parser.error("the output must not be the source file")
    if output.exists() and not args.force:
        parser.error(f"{output} exists: add --force to overwrite it")
    values = _values(parser, args)

    source, password = _open(parser, args)
    if args.unlocked:
        password = None
    with source as doc:
        if not any(page.get_text().strip() for page in doc):
            parser.error("the PDF has no text (a scan?), so nothing can be searched")
        found = _redact(doc, values, args.replacement, args.font_size)
        try:
            _save(doc, output, password)
        except (OSError, RuntimeError, ValueError) as error:
            parser.error(f"cannot save the output: {error}")

    # Values are reported by number, so private text never reaches the console or a log.
    for number, count in enumerate(found, start=1):
        print(f"value {number}: {count} removed" if count else f"value {number}: NOT FOUND")
    left = _remaining(output, values, password)
    locked = " (locked with the same password)" if password is not None else ""
    print(f"Saved {output}{locked}")
    if left:
        numbers = ", ".join(str(i + 1) for i in left)
        print(f"WARNING: still in the output: value {numbers}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
