# penzo-desktop

The Windows desktop app of Penzo. It opens Penzo in its own window.

## Requirements

It needs Windows and Python 3.11 or newer. The command line and the API work on other systems.

## Start it

```powershell
penzo-desktop
```

## Using it

1. **Create a family** with a name and a password of at least 12 characters.
2. **Save the recovery key** and type it back. It is shown only once.
3. **Sign in**, then pick who is using Penzo.

In **Manage profiles** you can add, edit, archive and remove profiles. Free allows 2 adults and
1 junior. In **Settings** you can change the password, check or replace the recovery key, set the
family's tax region and choose the primary family.

**Lock**, or closing the window, locks the family.

If you forget your password, use **Forgot password?** with the recovery key. There is no email reset:
if you lose both, the data cannot be recovered.

Profiles are not a security boundary. Anyone who knows the family password can read all of the
family's data.

## Options

| Option | What it does |
| --- | --- |
| `--version` | Show the version. |
| `--no-window` | Print the address instead of opening a window, so you can use a browser. |
| `--dev` | Reload the interface as you edit it. Needs Node.js; for development only. |

## License

Apache License 2.0. See [LICENSE](LICENSE).
