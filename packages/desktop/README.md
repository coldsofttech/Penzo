# penzo-desktop

The Windows desktop app of Penzo. It opens Penzo in its own window.

## Requirements

It needs Windows and Python 3.11 or newer. The command line and the API work on other systems.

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

## Using Penzo from your phone or another computer

By default only this computer can reach Penzo. Choose a mode to open it from other devices, which only need a browser (except with Tailscale). Keep the computer and Penzo running while you use it.

| Command | Who can reach it | You need |
| --- | --- | --- |
| `penzo-desktop --mode lan` | Devices on your Wi-Fi or network | Nothing else. Your browser warns about the certificate the first time: compare its fingerprint with the one Penzo shows. |
| `penzo-desktop --mode tailscale` | Your own Tailscale devices | [Tailscale](https://tailscale.com/download), signed in on this computer and on each device, with HTTPS certificates switched on. |
| `penzo-desktop --mode cloudflared` | **Anyone on the internet** with the address | [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/) on this computer. The address changes on every run. |

Each mode prints the address to open, and there is no app window. Press Ctrl+C to stop.

Add `--qr` to show a QR code and pairing code that a device must use before it sees anything. Without it, anyone who can reach the address can create a family, see family and profile names, and try passwords, so use `--qr` with `cloudflared`.

`--mode lan` uses port 8765; change it with `--port`. If Windows asks about the firewall, allow private networks only.

## Options

| Option | What it does |
| --- | --- |
| `--version` | Show the version. |
| `--activate-license FILE` | Install a licence file and exit. Needs the Pro add-ons. |
| `--no-window` | Print the address instead of opening a window, so you can use a browser. |
| `--mode none\|lan\|tailscale\|cloudflared` | Who can reach Penzo. The default, `none`, is this computer only. |
| `--qr` | With a network mode, make each device pair with a QR code or pairing code. |
| `--port` | The network port of `--mode lan` (default 8765). |
| `--dev` | Reload the interface as you edit it. Needs Node.js; for development only. |

## License

Apache License 2.0. See [LICENSE](LICENSE).
