# Security

How the API and the UI window protect requests. To report a vulnerability, see [SECURITY.md](../SECURITY.md).

## Under the UI window

Cornea's `SecurityMiddleware` guards every mounted route, so the API adds no token of its own:

- the `Host` must be on the allow-list (the bound `127.0.0.1:<port>` only)
- state-changing requests (POST, PUT, PATCH, DELETE) must carry a matching `Origin`
- a one-time start-up token is exchanged for an `HttpOnly`, `SameSite=Strict` session cookie
- responses carry a strict content security policy and other protective headers

`penzo_ui` therefore mounts the routes with API-key checks switched off. Never expose these routes any other way.

## Network modes

`--mode lan`, `tailscale` and `cloudflared` (`penzo_desktop/_remote/`) let other devices in:

- Cornea's one-browser start-up session is off (`public_paths=("/",)`), so the profile sign-in is
  what protects family data. With `--qr`, a gateway also requires a pairing cookie for every
  request. The code is new on each run, can pair several devices, and is in the QR code's address.
- Without `--qr`, the routes that need no sign-in are open to anyone who can reach Penzo: listing
  families and profiles, creating a family, signing in and recovering.
- The gateway checks the `Host` header, limits request bodies to 1 MiB, and refuses window controls
  and any native action Penzo did not add.
- After 10 failed password, recovery key or pairing attempts in 5 minutes, further attempts get a
  429. The count is shared by all devices, so someone guessing can lock the others out for a while.
- The server itself stays on `127.0.0.1`. For `lan`, a TLS forwarder listens on the network with a
  self-signed certificate kept in the data folder (`lan-cert.pem`, `lan-key.pem`). `tailscale` and
  `cloudflared` provide HTTPS; Cloudflare can see the traffic that passes through its tunnel.

## Standalone API

When run alone (`python -m penzo_api`), Cornea is absent, so the API protects itself:

- **API key:** protected routes need an `X-API-Key` header matching `PENZO_API_API_KEYS`. The app will not start without a key unless `PENZO_API_AUTH_MODE=none`, which is for local development only. Keys are compared in constant time and never logged.
- **Headers:** `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, a restrictive CSP, `Cache-Control: no-store` on `/api/` and HSTS over HTTPS.
- **Body limit:** requests declaring more than `PENZO_API_MAX_BODY_BYTES` get `413`. Also set a limit at your reverse proxy, since chunked bodies have no declared size.
- **Docs hidden:** `/docs`, `/redoc` and `/openapi.json` are off unless `PENZO_API_DOCS_ENABLED=true`.
- **Errors:** a `500` never shows details; they go to the log with the request ID.
- **Not included:** HTTPS, rate limiting, JWT and multi-user authentication, a database. Add them, or put the API behind a proxy, before exposing it publicly.

## Families and profiles

Each family has one encrypted database and one data key. The key is stored only wrapped: under the admin's password (the family password), under the recovery key and, separately, under each member's password. Passwords go through Argon2id and repeated wrong attempts are delayed per password.

Because every profile's password unwraps the same key, admin rights are access control enforced by Penzo, not a cryptographic boundary. Someone who has the data folder, a member password and their own code can read all of the family's data. Removing a profile deletes its wrap but does not change the data key, so a copy of the folder taken earlier still opens with the old password.

Family names, and profile names, avatars and the admin badge, are not encrypted so that sign-in can show them.

## Supply chain

Dependabot covers Python, npm and Actions. `audit.yml` checks locked dependencies weekly, dependency review blocks vulnerable additions, and the lock files are committed.
