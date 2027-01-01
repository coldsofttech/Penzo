# Security

How the `penzo` package protects passwords and local data, and what it leaves to the application.
To report a vulnerability, see [SECURITY.md](../../../SECURITY.md).

## Family passwords and keys

- Each family's data is encrypted with its own random 256-bit key (SQLCipher).
- That key is stored only encrypted (AES-256-GCM): under an Argon2id key from the password (at least
  3 passes, 64 MiB, 4 lanes, more passes on fast computers), and under a key from the recovery key.
- The recovery key is 160 random bits, returned once and never stored.
- Passwords must be 12 to 60 characters and are never stored.
- Five wrong attempts lock the family for 30 seconds, doubling up to 15 minutes. The count survives
  a restart. An unknown name and a wrong password give the same error.
- Logging out of a session overwrites the data key in memory. Python and SQLCipher may hold copies that
  cannot be wiped.

## Profiles

Profiles are an access convention, not a security boundary: one key opens all of a family's data.
Dates of birth are stored in the encrypted database, left out of `repr`, and database errors do not
repeat stored values.

## Statements, exports and logs

- The original of each imported statement is encrypted with AES-256-GCM under a key derived from the
  family's data key. Only the admin, or someone who owns every account it was imported into, can
  open it through Penzo.
- Exports are not encrypted, and a full export includes the original statement files. Keep them
  somewhere safe.
- Log files redact what they recognise, such as secrets, email addresses, amounts and account
  numbers. This is only a safety net: a merchant or a person's name cannot be recognised.

## Local data

- Your data stays on the computer. The only network calls are the HTTPS downloads of the
  [profile and release feed](feeds.md).
- Family databases hold no plaintext on disk, and temporary data stays in memory.
- New folders and files are created for their owner only. On Windows, the folder's access rules
  apply.
- An empty or relative data folder setting is ignored, so files are not written to the current
  folder.
- Tables and queries go through SQLAlchemy. The only literal SQL is fixed statements and the
  connection settings, whose one variable is the data key as hexadecimal.
- Schema upgrades run in one locked transaction, so a failure leaves the file unchanged.

## Add-ons

Add-ons are loaded from installed packages that register a `penzo.addons` entry point. They run
inside your program with all its permissions, so install only packages you trust. An add-on that
fails is logged and skipped, and the Free limit still applies.

## Not included

- **The family index is not encrypted.** Anyone who can read it can see family names and wrapped
  keys, and can try passwords against them offline, without the attempt limit. A strong password is
  the protection.
- **Attempt limits are not tamper-proof.** Whoever can edit the index can reset the count.
- **Other methods need no password.** `list`, `get` and `set_primary` work on the index alone. The
  application decides who may call them.
- **Read-only is not tamper-proof.** Penzo refuses changes to what is over the plan limit, but
  whoever has the file and a password can still write to it.

## Supply chain

The runtime dependencies are `sqlalchemy`, `alembic`, `sqlcipher3-wheels`, `argon2-cffi`,
`cryptography` and `pdfplumber`, locked in the root `uv.lock`, which is committed.
[security.yml](../../../.github/workflows/security.yml) scans the repository with Semgrep, and
[dependency review](../../../.github/workflows/dependency-review.yml) checks pull requests.
Dependabot and [audit.yml](../../../.github/workflows/audit.yml) check the root lock file, and CI
fails on a GPL licensed dependency.

## Rules to keep

- Keep every protection on unless the maintainer says otherwise, and document a new one here.
- Never log or show a password, a recovery key (except once, at creation) or a data key.
- Never put an amount, name, merchant, description or file name in a log message. IDs and counts are
  fine.
- Never build SQL from text.
- Explain any `# noqa` or `# nosemgrep` with a reason in the comment.
