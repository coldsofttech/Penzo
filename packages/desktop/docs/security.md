# Desktop security

How the `penzo-desktop` app protects the window, your data and the release files. Passwords and
local data are handled by the core library; see [Core security](../../core/docs/security.md). To
report a vulnerability, see [SECURITY.md](../../../SECURITY.md).

## The window and its server

- **One local server.** [Cornea Shell](https://pypi.org/project/cornea-shell/) serves the front end
  and the API together, reachable only from this computer by default.
- **Session cookie.** Only requests with the shell's session cookie reach the API, so the window
  needs no API key.
- **Users still sign in.** Each request for family data carries the sign-in token.
- **API protections.** The API limits the request body size and never returns the text of an
  unexpected error. See [API architecture](../../api/docs/architecture.md).

## Options that open it up

- `--mode lan`, `tailscale` and `cloudflared` let other devices reach Penzo. Add `--qr` so a device
  must pair first, above all with `cloudflared`, which is reachable from the internet.
- `--no-window` prints an address that signs a browser in. Treat it as a secret.
- `--dev` is for development only.

## Protections for other devices

In every `--mode`, each request is checked before it reaches the app:

- Only the expected host names are answered.
- Request bodies are limited in size.
- Controlling the computer's window, and actions Penzo did not add, are refused.
- Repeated wrong passwords, recovery keys or pairing codes are refused for a few minutes. All
  devices share one count.
- With `--qr`, a device must enter the code of this run. The cookie it gets is sent over HTTPS only
  and is not readable by the page, and only a limited number of devices stay paired.
- `--mode lan` uses HTTPS with a self-signed certificate, renewed before it expires. Compare the
  fingerprint shown before you trust it.

The limits are in `src/penzo_desktop/_config/remote.penzo.toml`. Changing them can weaken these
protections without any code change, so review edits to that file as you would code.

## Release files

- Releases attach SHA-256 checksums; compare them with your download.
- The app and setup are signed only when a signing certificate is configured. The certificate is
  written to the runner for the build and removed afterwards.
- The setup installs for the current user by default; "all users" needs administrator rights.
