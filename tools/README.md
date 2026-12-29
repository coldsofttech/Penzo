# Developer tools

Standalone scripts for working on Penzo. They are not part of any published package.

## pdf_redact.py

In `pdf_redactor/`; run it with [uv](https://docs.astral.sh/uv/) from the repository root.

Deletes private text from a PDF, for example before sharing a bank statement to report an import
problem. Drawing a black box over text in a browser or viewer leaves the text in the file; this
removes it and keeps the rest of the layout, so the statement can still be imported.

```sh
uv run tools/pdf_redactor/pdf_redact.py statement.pdf
```

It reads `.private.txt` from the folder you run it in, which holds one value per line, written as
the statement prints it: names, address lines, sort code, account number, IBAN, card digits and
payment references. Blank lines and lines starting with `#` are skipped, and matching ignores case.
The result is saved beside the original as `statement_masked.pdf`.

For references that change on every line, write `<numbers>` where the digits go, such as
`YBLUPI-<numbers>-G`. A pattern also matches when the reference wraps onto a second line.

For a password-protected PDF, give the password with `--password`, or use `--ask-password` to type
it at a prompt so it stays out of your shell history. The masked copy is locked with the same
password; add `--unlocked` to save it without one.

```sh
uv run tools/pdf_redactor/pdf_redact.py locked.pdf --password "secret"
```

### Options

| Option | Does |
| --- | --- |
| `-f`, `--values-file <file>` | Read the values from another file |
| `-v`, `--value <text>` | Remove this value; repeatable. `.private.txt` is then not read unless given with `-f`. Your shell history may keep it |
| `-o`, `--output <file>` | Save the result elsewhere |
| `-r`, `--replacement <text>` | Write this in place of each value (default `XXXX`) |
| `--font-size <size>` | Size of the replacement text (default 7) |
| `--password <text>`, `--ask-password` | Open a locked PDF |
| `--unlocked` | Save the copy of a locked PDF without a password |
| `--force` | Overwrite the output if it exists |

Git ignores `.private.txt`. Keep any other values file and every real statement outside the
repository.

### What to expect

- The result reports each value by its number in your list, not its text, so private text never
  reaches the terminal. `-v` values are numbered first.
- Form fields and comments are searched too. Document details (metadata), bookmarks and attached
  files are removed.
- A PDF with no text, such as a scan, is refused.
- Exit code `0` means none of the values can be found in the output, `1` that one still can, and `2`
  that the arguments or a file could not be used. A `NOT FOUND` value does not change the exit code.

Before sharing the result:

- Check every `NOT FOUND` line. The value is usually spelled or spaced differently in the PDF.
- Select all the text in the output, paste it into an editor and read it through.
- Look at images and barcodes yourself. Text inside them is not searched.

Test fixtures must not be redacted real statements: make them up from scratch.

The script declares its own dependency, [PyMuPDF](https://pymupdf.readthedocs.io/) (AGPL-3.0),
which `uv run` installs in a separate environment. It is not a Penzo dependency.
