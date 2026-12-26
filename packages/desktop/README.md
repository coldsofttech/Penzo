# penzo-desktop

The Windows desktop app of Penzo. It opens Penzo in its own window.

## Requirements

It needs Windows and Python 3.11 or newer. The command line and the API work on other systems.

## Start it

```powershell
penzo-desktop
```

## Using it

1. **Create a family** with a name, your own name, your date of birth and a password of at least 12
   characters. You are the family's admin, so you must be 18 or over.
2. **Save the recovery key** and type it back. It is shown only once.
3. **Sign in**: choose the family, then your profile, then enter your password.

The admin uses **Profiles** to add, edit, archive and remove profiles and to reset passwords. Penzo
shows a temporary password once, and that person chooses their own when they first sign in. Free
allows 2 adults (the admin is one) and 1 junior. In **Settings** everyone can change their avatar and password, and the admin can also
check or replace the recovery key, set the family's tax region and choose the primary family.

Members can change their own name, avatar and password.

**Log out**, or closing the window, logs out of the family.

If you forget your password, use **Forgot password?** with the recovery key. There is no email reset:
if you lose both, the data cannot be recovered.

Profile passwords control who can do what in Penzo. They do not encrypt each person's data
separately.

## Options

| Option | What it does |
| --- | --- |
| `--version` | Show the version. |
| `--no-window` | Print the address instead of opening a window, so you can use a browser. |
| `--dev` | Reload the interface as you edit it. Needs Node.js; for development only. |

## License

Apache License 2.0. See [LICENSE](LICENSE).
