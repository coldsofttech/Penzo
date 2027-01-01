# Penzo API

The HTTP API of Penzo. It runs on your own computer and, by default, only that computer can reach
it.

This API is there for the Penzo desktop app. Running it on its own, as below, is for
development only.

## Requirements

It needs Python 3.11 or newer.

## Start it

Set an API key, then start the server:

```bash
export PENZO_API_API_KEYS='["choose-a-long-secret"]'
python -m penzo_api
```

On Windows PowerShell, set the key with `$env:PENZO_API_API_KEYS='["choose-a-long-secret"]'`.

The server listens on `http://127.0.0.1:8000`. Send your key in the `X-API-Key` header on
every request under `/api/v1`. `/health` and `/ready` tell you whether the server is running.

## What you can do

All paths start with `/api/v1`.

| Area | Paths |
| --- | --- |
| Families, sign-in and settings | `/families`, `/session`, `/profiles` |
| Accounts and institutions | `/accounts`, `/institutions` |
| Transactions, transfers and refunds | `/transactions` |
| Statement imports | `/importers` |
| Categories, rules and merchants | `/categories`, `/category-rules`, `/merchants` |
| Notifications | `/notifications` |
| Export to CSV or JSON | `/exports` |
| Bank profile updates | `/feed` |
| Licence and add-ons | `/license`, `/addons` |
| Help, checks and logs | `/guides`, `/diagnostics`, `/log-settings` |

## Host it inside your own app

`create_router()` returns the `/v1` routes for an app that already signs its users in. It checks
no API key, so mount it only behind your app's own authentication.

```python
from fastapi import FastAPI
from penzo_api import create_router

app = FastAPI()
app.include_router(create_router(), prefix="/api")
```

If your app has a save dialog, `create_export_router(choose)` adds routes that export to a file in
the background. Never serve them to a network.

## Sign in

1. `POST /api/v1/families` with a `name`, `admin_name`,
   `date_of_birth` (18 or over) and `password` creates a family and its admin
   profile. Save the recovery key in the answer: it is shown only once.
2. `GET /api/v1/families/{family_id}/profiles` lists who can sign in. `POST /api/v1/families/login`
   with a `profile_id` and that profile's password returns a `token`; leave `profile_id` out to sign
   in as the admin.
3. Send `Authorization: Bearer <token>` to work with that family, for example `/api/v1/profiles`.
4. `DELETE /api/v1/session` logs out. Stopping the server logs out everything.

To show a plan limit before asking for details, call `GET /api/v1/families/availability` or, when
signed in, `GET /api/v1/profiles/availability`.

Forgot the password? `POST /api/v1/families/recover` with the recovery key sets a new one.

Adding a profile, or `POST /api/v1/profiles/{profile_id}/reset-password`, returns a temporary
password. Until the member changes it, most routes answer 403, as do admin routes for a member.

These checks are made by Penzo. Every profile's password opens the same family data.

Turn on `PENZO_API_DOCS_ENABLED` to see every route, or read the
[OpenAPI document](https://github.com/coldsofttech/Penzo/blob/main/packages/api/docs/openapi.json).

## Settings

Set these as environment variables, or in a `.env` file in the folder you start the server from.

| Setting | Default | What it does |
| --- | --- | --- |
| `PENZO_API_API_KEYS` | none | The accepted API keys, as a list. Required unless sign-in is off. |
| `PENZO_API_AUTH_MODE` | `api_key` | `none` turns sign-in off. Use it for local development only. |
| `PENZO_API_HOST` | `127.0.0.1` | The address to listen on. |
| `PENZO_API_PORT` | `8000` | The port to listen on. |
| `PENZO_API_LOG_LEVEL` | `info` | How much is printed to standard error. Log files have their own setting, `/log-settings`. |
| `PENZO_API_DATA_DIR` | your user data folder | Where families are stored. |
| `PENZO_API_DOCS_ENABLED` | `false` | `true` serves the interactive docs at `/docs`. |
| `PENZO_API_CORS_ORIGINS` | empty | Web pages allowed to call the API, as a list. |
| `PENZO_API_MAX_BODY_BYTES` | `1048576` | The largest request accepted. Statement uploads allow about 14 MB, for a 10 MB file. |

## Accounts

`/api/v1/accounts` lists, adds, changes, closes, reopens and deletes the signed-in profile's own
accounts, and `/api/v1/currencies` lists the currencies they can use. The admin can add
`?everyone=true` to the list to see every profile's accounts (others get `403`); each account's
`profile_id` says whose it is. Only the owner can change an account. Each account has a `country`
(an ISO code such as `GB`; `/api/v1/countries` lists them). Current, savings, credit and wallet accounts need it, and an `institution`; other
accounts default to the profile's tax region.
The session reports the family's `main_currency`; the admin sets it with
`PUT /api/v1/session/main-currency`.

An account can also hold `account_number`, `sort_code` (UK), `ifsc` (India), `routing_number` (US),
`card_ending` and `email`, depending on its type and country. Send `null` to clear one.

To remove a profile that has
accounts, send `transfer_accounts_to=<profile id>` or `delete_accounts=true`.

## Institutions

`GET /api/v1/institutions` lists the shipped institutions and the family's own. The admin can also:

- `GET /api/v1/institutions/pending`, and `POST` to `/pending/approve`, `/pending/merge` and `/pending/dismiss` (admin only)
- `POST /api/v1/institutions` with `name`, `kind` (`bank`, `building_society` or `company`) and an
  optional `country` (`UK`, `IN` or `US`)
- `PATCH /api/v1/institutions/{id}` to change one; accounts follow a new name
- `DELETE /api/v1/institutions/{id}`; accounts keep the name

`GET /api/v1/notifications` lists your notifications; `POST /api/v1/notifications/{id}/read` and
`POST /api/v1/notifications/read` mark one or all of them as read.

## License

Apache License 2.0. See [LICENSE](LICENSE).
