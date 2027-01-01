# penzo-desktop

The Windows desktop app of Penzo. It opens Penzo in its own window.

## Requirements

It needs Windows 11 (Windows 10 is not supported) and Python 3.11 or newer. The library and the API work on other systems.

## Install it

Download the setup (or the portable zip) from the [releases page](https://github.com/coldsofttech/Penzo/releases). Setup asks you to accept the licence agreement and installs for you or for everyone. Uninstalling keeps your data unless you choose to remove it.

## Start it

```powershell
penzo-desktop
```

## Using it

1. **Create a family** with a name, your own name, your date of birth and a password of at least 12
   characters. You are the family's admin, so you must be 18 or over.
2. **Save the recovery key** and type it back. It is shown only once.
3. **Sign in**: choose the family, pick your profile on the "Who's using Penzo?" screen, then enter your password. **Switch profile** takes you back.

The admin uses **Profiles** to add, edit, archive and remove profiles and to reset passwords. Penzo
shows a temporary password once, and that person chooses their own when they first sign in. Free
allows 2 adults (the admin is one) and 1 junior. In **Settings** everyone can change their avatar and password, and the admin can also
check or replace the recovery key, set the family's tax region and choose the primary family.

Members can change their own name, avatar and password; adults can also change their date of birth and tax region.

Account numbers and other account details start hidden. Use the eye button in the menu to show or hide them.

**Log out**, or closing the window, logs out of the family.

If you forget your password, use **Forgot password?** with the recovery key. There is no email reset:
if you lose both, the data cannot be recovered.

Profile passwords control who can do what in Penzo. They do not encrypt each person's data
separately.

### Categories

Categories show as cards or rows, following the view you chose for your other lists. Open a category to see its subcategories, or use **Expand all**. Search by name, filter by type or source, and use the menu beside an entry to add a subcategory, rename it or remove it. The admin reviews what members added from the approval button at the top.

## Keyboard shortcuts

Press **F1**, or open **Settings → Help**, to see every shortcut. For example,
**Ctrl+Shift+T** opens Transactions, **Ctrl+N** adds a new item and **Alt+S** shows or
hides account details. In a web browser, some keys (such as Ctrl+N and Ctrl+Shift+T)
belong to the browser and do not reach Penzo.

In a page’s filters (**Ctrl+Shift+F**), **↑** and **↓** move between choices, **→** opens a
filter’s values, **Enter** picks one and **←** closes them. With Pro, **Ctrl+Shift+L** opens Rules.

## Using Penzo from your phone or another computer

With Pro, adults can open **Remote** from the account menu and share Penzo while it is open on this computer. Other devices only need a browser (and Tailscale, if you choose it), and sign in with a profile’s password.

| Choice | Who can reach Penzo | You need |
| --- | --- | --- |
| LAN | Devices on your Wi-Fi or network | Nothing else. The browser warns about the certificate the first time: compare its fingerprint with the one Penzo shows. |
| Tailscale | Your own Tailscale devices | [Tailscale](https://tailscale.com/download), signed in on this computer and on each device, with HTTPS certificates switched on. |
| Cloudflared | **Anyone on the internet** with the address | [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/) on this computer. The address changes every time. |

The page shows the address and a QR code, and by default a pairing code that a device must enter before it sees anything. Without the code, anyone who has the address can create a family, see family and profile names and try passwords. Closing Penzo ends every connection. LAN uses port 8765; if Windows asks about the firewall, allow private networks only.

## Options

| Option | What it does |
| --- | --- |
| `--version` | Show the version. |
| `--activate-license FILE` | Install a licence file and exit. Needs the Pro add-ons. |
| `--dev` | Reload the interface as you edit it. Needs Node.js; for development only. |

## Exit codes

Scripts and installers can check how `penzo-desktop` ended.

| Code | Meaning |
| --- | --- |
| `0` | It closed normally (including with **Ctrl+C** while running), a licence was installed, or `--help` or `--version` was shown. |
| `1` | Something failed: the app could not start, the licence was not installed or the demo data could not be used. |
| `2` | An option was wrong or incomplete. |

## License

Apache License 2.0. See [LICENSE](LICENSE).
