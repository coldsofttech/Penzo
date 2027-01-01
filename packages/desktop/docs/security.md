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

- `--browser` prints an address that signs a browser in. Treat it as a secret.
- `--dev` is for development only.
- Sharing with other devices is done by the Pro Remote add-on. It starts a second server on this
  computer, and every request to it goes through the add-on's checks first. The window's own server
  keeps its one-browser sign-in.
- The desktop app never shares its window controls, actions it did not add, or the `remote.*`
  actions, so a device cannot control sharing.

## Files and add-ons

- An export goes only to the path you pick in the window's save dialog. With `--browser` there is no
  window, so there is no dialog.
- The installed app also loads add-ons from the `addons` folder beside `penzo.exe`. They run with all
  of the app's permissions, and are added after the app's own modules, so they cannot replace them.
- When the front end crashes, only the kind of error and the component are logged, never the message.

## Release files

- Releases attach SHA-256 checksums; compare them with your download.
- The app and setup are signed only when a signing certificate is configured. The certificate is
  written to the runner for the build and removed afterwards.
- The build checks Microsoft's signature on the WebView2 bootstrapper before packing it into setup.
- The setup installs for the current user by default; "all users" needs administrator rights.
