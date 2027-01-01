# Changelog

All notable changes to `penzo-desktop` are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

- Keyboard shortcuts for moving between pages and for common actions, listed in a sortable table under **Settings → Help** (F1). In the filters, → and ← open and close each filter’s choices, and Enter picks one.
- Pro: **Ctrl+Shift+L** opens Rules.
- An account’s page shows the date of its latest balance and the history of its statements.
- Pro: open or undo a statement from that history, and see or track the months with no statement, in a slim bar you can close when only warned.
- Pro: **Undo import**, from a transaction's menu or right after importing.
- You can delete a single imported transaction, without removing the rest of its statement.
- Pro: **View statement** opens a transaction’s original CSV or PDF statement.
- The **Notifications** widget lists the top 5 or top 10, chosen in its settings.
- Pro: **Reporting** can group by account on every tab, with more chart types.
- The Reporting **Calendar** offers Week, Month and Year.
- **Reporting** can list spending by category or merchant, and its periods run Day, Week, Month, Year, Custom.
- Pro: several currencies in one account, **Show in** converted totals and **Exchange rates** settings.
- The **Spending chart** widget's chart type, grouping and currency moved into its settings, with a new **Show details** choice.

### Fixed

- The notification count stays over the bell when the sidebar is expanded.
- Without Pro, **Reporting** no longer shows the Day, Week and Custom buttons.
- INR amounts are grouped in lakhs, such as ₹1,20,000.00.
- **Link to a payment** now shows only when **Refund** is selected.
- Calendars and dropdowns near the bottom of a page now open upwards when there is more room there.
- A thin dark line no longer shows down the left edge of the window on a second screen with different scaling.

### Changed

- The desktop app now needs Windows 11; Windows 10 is no longer supported.
- Setup installs the Microsoft Edge WebView2 runtime if it is missing.
- When a signing certificate is configured, the uninstaller is signed too.
- The progress line shown when importing several statements is now a slim, full-width bar.
- **Plans & features** lists more of what Free and Pro include, such as rules, exports and comparisons, and states what the trial adds.
- Removing a category asks where its transactions go.
- `--demo data` takes its sample data from your own `.demo-data.json` (or `--data-file`); without one the demo starts empty. It can include your own categories, subcategories, merchants and years of transactions, and a licence to try Pro. The terminal never shows the password. What the admin adds waits for approval, except what another member's sample data needs.
- Accounts and their preview are now laid out like bank cards.
- My profile, the light or dark theme, Settings and Log out are now in a menu behind your avatar, which shows your name and role.
- The "Who's using Penzo?" screen is now a split view with smaller, slimmer profile tiles and a short introduction to Penzo. More than three profiles are listed as rows.
- Forms explain missing or short values in Penzo's own style instead of the browser's popup.
- Dates are typed as dd/mm/yyyy or picked from Penzo's own calendar.
- Recovery keys are grouped and capitalised as you type.
- Mandatory fields are marked with an asterisk.
- Password fields have an eye button to show what you typed, in the app and in a browser.
- A plan limit is shown as soon as you choose to add a family or profile, marked with a Pro tag, with a friendlier upgrade message.
- The window and the app now show the Penzo icon.
- The desktop app is now its own package, `penzo-desktop`, with its own version.
- The command that opens the desktop app is now `penzo-desktop`.

### Added

- Pro: **Regular payments** (`Ctrl+Shift+G`) with suggestions, amount-change and missed-payment alerts, Home widgets and a report.
- Pro: the Missing Statements widget is now **Missing items** and also lists missed payments.
- Pro: a **Missing Statements** widget on Home lists the accounts with months that have no statement.
- **Rules** in the menu, under Categories, opening the Pro rules page, an offer to update past transactions, and why a category was chosen.
- Licence expiry banner coloured by urgency, days left on the License tab, and Diagnostics under Settings › About.
- The licence agreement points to the third-party licences, which now include the front end.
- The installed app no longer carries command-line libraries it does not use.
- Export from the Transactions screen, and export the family's data as CSV or JSON from **Settings > Family**. Exports are prepared in the background.
- **Reporting** page, **Summary** widget and **Month starts on day** setting.
- Reporting **Calendar** and **Charts** tabs, Pro period choices, the **Spending chart** widget and **Week starts on** setting.
- A transfer's fee is listed as its own **FX fee** entry, linked both ways to the sending side.

- A transfer between currencies has a **Fee and exchange rate** section showing what was converted, and **Plans & features** lists the currency features.
- **Settings > Family** has a **Main currency** choice, which **Spending by category** starts on.
- The home banner shows a drawing and lines suited to a junior’s age, and a birthday drawing for juniors and adults.
- Ready-made periods and quick filters in the Transactions page's Filters menu.
- A family setting for transfers between profiles, and family accounts in **To account**.
- A **Transfer** switch on transactions, with the other account in place of the merchant.
- A **Transactions** page, and an opening balance on accounts.
- Settings › About offers bank profile updates and new releases, and can check when Penzo starts.
- A Windows zip and setup with a licence agreement.
- The admin sees every member's accounts, view only, with a **User name** column and filter that starts on their own.
- A Banks & companies screen for the admin, and name suggestions that filter as you type when adding an account.
- An Accounts screen, and a choice to transfer or delete accounts when removing a profile.
- Pro: **Remote** in the account menu shares Penzo over your network, Tailscale or Cloudflared while it is open, with a QR code and pairing code.
- Create a family, sign in, reset a forgotten password with a recovery key, and log out.
- A "Who's using Penzo?" profile picker, profile management and settings. Closing the window logs out.
