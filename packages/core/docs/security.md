# Security

How the `penzo` package protects passwords and local data, and what it leaves to the application.
To report a vulnerability, see [SECURITY.md](../../../SECURITY.md).

## Family passwords

- Passwords are hashed with scrypt (n=16384, r=8, p=1) and a fresh random salt, never stored as
  written, and compared in constant time. The settings are stored with each hash.
- Passwords must be 12 to 1024 characters.
- `Family` records never carry the password hash.

## Local data

- Everything stays on the computer in one SQLite file. The package makes no network calls.
- New folders and the database file are created for their owner only. On Windows, the folder's
  access rules apply.
- An empty or relative data folder setting is ignored, so the file is not written to the current
  folder.
- Tables and queries go through SQLAlchemy. The only literal SQL is fixed statements that take no
  input.
- Schema upgrades run in one locked transaction, so a failure leaves the file unchanged.

## Add-ons

Add-ons are loaded from installed packages that register a `penzo.addons` entry point. They run
inside your program with all its permissions, so install only packages you trust. An add-on that
fails is logged and skipped, and the Free limit still applies.

## Not included

- **No encryption.** Anyone who can read the database file can read its contents, including family
  names and the hashes of deleted families. Protect it as you would any financial data.
- **No sign-in or lockout.** `verify` checks a password but does not limit attempts, and the other
  family methods do not ask for one. The application decides who may call them.
- **No enforced read-only.** `is_read_only` reports the plan limit; the application must respect it.
- **Family names are not secret.** `verify` answers faster for a name that does not exist.

## Supply chain

The runtime dependencies are `sqlalchemy` and `alembic`, locked in `uv.lock`, which is committed.
[security.yml](../../../.github/workflows/security.yml) scans the repository with Semgrep, and
[dependency review](../../../.github/workflows/dependency-review.yml) checks pull requests.
Dependabot and [audit.yml](../../../.github/workflows/audit.yml) only cover the root lock file, not
this package's.

## Rules to keep

- Keep every protection on unless the maintainer says otherwise, and document a new one here.
- Never log or show a password or its hash.
- Never build SQL from text.
- Explain any `# noqa` or `# nosemgrep` with a reason in the comment.
