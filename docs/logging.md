# Logging

## Where logs go

`logs/` under the data folder: on Windows `%LOCALAPPDATA%\ColdSoft Technologies\Penzo\logs\`. A
custom data folder has its own. Files are `penzo-<day>.log`, with `.1`, `.2` and so on once a day
reaches a fifth of the space limit. They are never renamed, so processes can share the folder.
Each line is one JSON object.

## Settings

Saved in `log-settings.json` in the data folder. Changing them applies at once in the process that
changes them, and in others when they next start.

| Setting | Values | Default |
| --- | --- | --- |
| `mode` | `off`, `errors`, `normal`, `debug` | `normal` |
| `keep_days` | 1 to 365 | 14 |
| `max_mb` | 1 to 1000 | 50 |

- Library: `client.log_settings()` and `client.set_log_settings(penzo.logs.LogSettings(...))`.
- API: `GET` and `PUT /api/v1/log-settings`, for family admins.
- Desktop: **Settings › Family › Logs**.

The mode applies to Penzo's own loggers. Other libraries are written from warnings up, and only
by the API and the desktop app: their debug messages can hold the text of a statement.
`PENZO_API_LOG_LEVEL` still sets what the server prints to standard error.

## Writing log messages

Use `logging.getLogger(__name__)`. **Never pass an amount, name, merchant, description, file name,
password, key or token.** IDs and counts are fine.

`penzo.logs` also redacts what it recognises (secrets, query strings, email addresses, amounts,
account, card and sort code numbers, home folder names, database parameters). This is only a safety
net: a merchant or a person's name cannot be recognised. Errors are written as their types and the
places they passed through, never their messages.

The API writes one line per request with the route's pattern, never the address asked for.
