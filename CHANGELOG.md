# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- **Account balances** and **Transfers** home page widgets; Pro adds balance trends, grouping by bank and transfer totals by route. Also in Python and the API.
- A **Recent transactions** home page widget, in place of Recent activity.
- A **Getting started** card on the home page, with your first steps. It goes once all are done.
- **Notifications** and, on Free, **Plan usage** home page widgets. Also in Python and the API.
- A **Custom** home page period, with From and To dates.
- Pro: Money in / Money out is compared with the period before.
- **Spending by category** can show its chart, its details or both.
- A **Money in / Money out** home page widget, with breakdowns by account or bank; a monthly trend, top categories and merchants are Pro. Also in Python and the API.
- Widgets are added to the home page from a searchable list.
- A **Total balance** home page widget, by account type, bank & company or account, with a total for each currency.
- Add many transactions to an account in one step from Python.
- The home banner shows a drawing and lines suited to a junior’s age, and a birthday drawing for juniors and adults.
- `penzo-desktop --demo data` takes its sample data from your own `.demo-data.json` (or `--data-file`); without one the demo starts empty. It can include your own categories, subcategories, merchants and years of transactions, and a licence to try Pro. The terminal never shows the password.
- The home page greets you with an illustrated banner that changes with the time of day, season, special days and your birthday.
- The home page shows **Spending by category** for a chosen period, with a breakdown by subcategory. Each profile can resize or adjust it, and arrange, remove or add home page widgets. Also in Python and the API.
- A **Plans & features** page for the admin, comparing Free and Pro, in the account menu (**Upgrade to Pro** on the Free plan) and from the upgrade prompts. Also in Python and the API.
- Merchants have an optional **Keywords** column. Pro adds your own keywords, to built-in merchants too, to recognise them on statements.
- An imported transaction's description can be reworded, and the bank's wording restored.
- Ready-made periods on the Transactions page, such as last 30 days or month to date, and filters for money in or out, uncategorised and no merchant.
- The admin can allow transfers between family members’ accounts under **Settings > Family**, off by default.
- Record a transfer between your accounts in one step with the new **Transfer** switch. Transfers between your own accounts no longer count as money in or out.
- Transaction search finds anything about a transaction, including its category, account, amount or date.
- A **Transactions** page to search, filter and total your money in and out, add cash and other transactions by hand (deleting one asks you to type `confirm`), and change their category, merchant and note. Pro changes many categories at once.
- Imported transactions are given a category and merchant automatically, with built-in rules for salary and other money in, bills, cash and transfers. Typed text no longer becomes a new merchant. Pro adds rules for more categories and UK, India and US bank wording, remembers the categories you change, and files monthly repeating payments as subscriptions.
- Accounts can have an opening balance, and then show their current balance.
- Signed bank profile updates and new release notices, offered in the desktop app and available from Python and the API.
- Saving a statement format now warns when it won't apply to the account you're importing into.
- A file matching a saved statement format is read with it and opens at review, and the import says where its columns came from.
- Pro: import several statement files at once.
- Pro: statement import warns at review and in the result when the running balance does not add up.
- A PDF covering several accounts, such as Monzo's with its Pots, asks which section to import.
- A PDF whose dates have no year asks which year the statement ends in.
- Import digital PDF statements, including password-protected ones, with the option to remember the password for the account. Scanned PDFs are refused.
- Statement files can now be up to 10 MB.
- Reading and saving a statement shows progress and can be cancelled, saving nothing. The API can run both as background jobs.
- Files can be dropped onto the app, for a statement or a license.
- Statements from the main UK, India and US banks are read without choosing columns, including files with a separate Dr/Cr column.
- Bank of America current and savings statements now show their running and closing balances.
- Import CSV bank statements from the **Accounts** screen, the API or Python: review the rows, skip ones already saved and save the rest in one go. It takes four steps: file, columns, review and import. Column choices can be saved as statement formats, optionally for a bank and account type, and reused by the family, from the app, API or Python. Duplicates are found by the bank's transaction ID when the file has one.
- The Statement formats page has a tidier table, search and filters, and a format count.
- Merchants can have an optional type, such as Shop, Utility or Company (Pro adds more), in the desktop app, API and Python. Each type has its own icon.
- The merchants Penzo ships with are available in Python as `Merchant`: ten each for the UK, India and US, and ten global ones. Pro adds the rest as `ProMerchant`.
- Free allows 5 merchants of your own for each family; Pro has no limit.
- Merchants have a region (UK, India, US or Global): filter by it, add it as a column, or set it on your own merchants.
- The desktop app has a **Merchants** page in the menu, listing built-in and your own merchants with search, filters and columns. Only the category of a built-in one can be changed, and it cannot be removed. Removing your own asks you to type its name. The admin reviews members’ new merchants on the same page.
- Penzo Pro now recognises many more UK and India merchants, and US merchants for the first time.
- `--activate-license FILE` installs a licence file from the command line.
- Python code can choose a free category icon as `Icon.BASKET`, as well as by name.
- A button copies a new recovery key to the clipboard.
- A license request is shown as one email draft, with a copy button for the address, subject and message. Enter a license key or file under Settings to unlock installed add-ons, or prepare a trial or Pro request, even before add-ons are installed. Also in the library (`client.license`) and API (`/api/v1/license`).
- The free plan now offers 15 built-in banks and companies (5 each for the UK, India and the US) and 5 of your own per family. Other built-in ones, and unlimited custom ones, come with Pro.
- The free plan includes 5 categories (plus Transfers, Cash and Other), 5 of your own, and up to 5 subcategories in each. Pro adds more and has no limit.
- Categories and subcategories have icons, chosen from a searchable dropdown. The free plan offers 40 category icons and 10 profile avatars; Pro unlocks the rest.
- A **Categories** screen, API and Python support for categories, subcategories, merchants and category rules, with a default list for UK, India and US households. Members' additions wait for the admin's approval.
- The desktop app is released as a Windows zip and setup with a licence agreement.
- The family admin can see every member's accounts, view only, through an **Own** / **All profiles** switch, with a **User name** column and filter.
- Account numbers and bank codes are checked against each country's rules, including IBAN and US routing number checksums, with errors shown as you type.
- The account list shows only the end of account and card numbers when details are shown, and hides them completely otherwise.
- Every profile avatar now has a name, such as Piggy bank.
- Every country now has a full name, such as India, alongside its code.
- Every currency now has a full name, such as Great British Pound, alongside its code, and amounts can be formatted with its symbol and separators.
- Every profile can browse banks and companies. The family admin can add ones that are missing from the list, then rename or delete them. New names typed on accounts wait under Pending approval for the admin to approve, merge or dismiss.
- A Notifications bell in the menu, with a drop-down and a full page, a table with date and time, search, filters, sorting, column choice and pages; the admin is told about names waiting for approval, with a pop-up at the bottom right when one arrives. Notifications can be marked as read and stay as history once handled. Deleting one asks you to type its name.
- The Banks & companies screen now matches Accounts, with rows or cards, search, filters, sorting, a column picker and a preview while editing. It also lists the built-in ones, marked System or User.
- Accounts and Banks & companies show 10 entries to a page, with a page size you can change on the list or set as your default in Settings.
- Adding or editing an account now shows a live preview of its card, with an icon dropdown for the account type and quick starts on an empty list. The preview and saved cards also show the account details.
- The account form now requires a bank or company and a country where the account type needs them, renames Main currency to Currency, and has an optional Details section for account numbers.
- The account form has a slimmer, softer look, with matching dropdowns.
- Each account has a country, which sets its usual currency and the banks and companies suggested.
- Each profile can add private accounts, rename, close, reopen and delete them. Free limits apply per account type, and removing a profile asks what to do with its accounts.
- Family databases can now hold accounts, statements and transactions, and imported values cannot be changed.
- An eye button in the menu shows or hides account details, which start hidden at every sign-in.
- Penzo has its own logo, app icon, tray icon and installer artwork, in light and dark.
- `penzo-desktop --mode lan`, `tailscale` or `cloudflared` opens Penzo to phones and other computers, and `--qr` makes each device pair first.
- `penzo-desktop --demo` tries the app with temporary data, `--demo data` adds a sample family with a UK current account and an India savings account, and `--browser` is another name for `--no-window`.
- Profile avatars are now a set of 20 icons, and everyone can change their own from Settings.
- `Money` and `MoneyError` can now be imported directly from `penzo`.
- New helpers for UUID ids, UTC timestamps and statement dates kept exactly as read.
- Deleting transactions, statements and batches is now reversible: records are marked deleted instead of removed, hidden by default, and can be restored. Deleting a batch can include its statements and transactions.
- You can create a family with a name and a password. Names are unique regardless of capitals and passwords need 12 to 60 characters.
- Each family's data is encrypted, with a one-time recovery key in case the password is forgotten.
- Each family can have adult and junior profiles. Free allows 2 adults and 1 junior; Pro has no limit.
- Whoever creates a family is its first profile and admin, and every profile needs a date of birth. Each other profile signs in with its own password, starting from a temporary one Penzo generates, and only the admin manages the family.
- The HTTP API can create, log in to and recover families and manage profiles.
- The desktop app has sign-in, a "Who's using Penzo?" profile picker, profile management and settings, and logs out when closed.
- The command that opens the desktop app is now `penzo-desktop`.
- A redesigned desktop app with an icon sidebar, a home screen, light and dark themes and a loading screen.
- Free allows one family on a computer. Pro can keep several families, and if Pro ends no family is deleted: one stays editable and the others become read-only.
- CI, security and release workflows now check and release each package separately.
- New `penzo-addon-api` package: the contract Penzo's licensed add-ons build on, so Pro features can check a licence.

### Changed

- Banks & companies, Merchants and Categories moved to a new **Manage** group in the menu.
- Built-in categories and subcategories can no longer be renamed, given a different icon or removed.
- Banks, companies and merchants are shown as cards in the same bank-card style as accounts, and cards in a list are all the same height.
- Account cards show the balance, or the net of transactions, and the accounts table has a **Balance** column shown by default.
- The Accounts filter for institutions is now called **Bank or company**, and the search box reads **Search name**.
- An account's opening balance and its date are now inside **Details**.
- An account's page names it in the heading and lists its transactions below.
- The account preview shows the net of its transactions when there is no opening balance, and words the balance as overdrawn, owed or in credit.
- The statement review shows the balance check as a card, and also says when the balances add up.
- Choose your own colours for money in, money out and transfers under **Settings > Display**. Money out now starts grey and transfers blue.
- Transactions can show Merchant and Description as separate columns, chosen from Columns.
- Transaction notes no longer show under Details; turn on the Notes column to see them.
- A transaction only offers categories that suit money in or out, with a refund option for money in.
- A transaction's merchant is picked from a searchable list; a new one you type is saved to Merchants.
- The Transactions page matches the other lists: date and amount ranges are inside Filters, totals are cards, rows have icons, you can choose the columns (including sub-category, notes and currency), sort by any of them and an empty list shows what to do next.
- The add and edit transaction popup has a two-column layout, a live preview and Penzo-styled dropdowns.
- The License tab no longer lists each feature as locked or unlocked.
- My profile no longer shows a divider line above its Save and Change buttons.
- Profile cards on the sign-in screen keep the same size and stay centered, however many there are.
- Removing a category or subcategory now asks you to type its name first.
- Settings now matches the other pages, with its sections grouped into Family, Display, License and About tabs. About shows the version, your plan and the installed add-ons straight away. Your avatar and password are now changed only on My profile. The "primary" family is now called the default family there.
- The accounts table's "Institution" column is now called "Bank or company".
- The Categories screen has card and rows views, subcategories that open and close, search, filters and paging. Merchants and rules are hidden from the screen for now.
- The profile form matches the Accounts form, the avatar is picked from a dropdown, and the buttons now read Archive and Delete.
- Clicking a date box opens its calendar.
- Resetting a password asks first, and the temporary password opens in a popup with a copy button.
- Editing a junior who is now 18 offers to make them an adult, or says Pro is needed, instead of an age error.
- The profile type list marks locked types with the Pro badge, and the Pro banner no longer displaces the fields.
- A date of birth that does not fit the profile type is explained under the field, with a button to switch type.
- A new profile starts on an unused avatar, and avatars in use are faded with their owner's name.
- Restoring a profile over the free limit shows the Pro card, and errors on the Profiles screen show as a banner you can close.
- Only the admin sees Family > Profiles; everyone edits their own name and avatar on My profile, from the account menu. Adults can also change their date of birth and tax region there.
- Avatars used by another profile can no longer be picked.
- Success messages on My profile and Settings now show as a banner you can close.
- The three-dots menu on account and company cards now sits in the top right corner.
- Menus draw one line above the actions in red, instead of one above each.
- The Profiles screen now looks and works like the other lists, with rows or cards, search, filters, column choice, sorting, paging and an actions menu, with cards laid out like account cards. Opening a profile shows it read-only until you choose Edit. Long actions in menus stay on one line. The profile password notice is now only in Settings.
- My profile, the light or dark theme, Settings and Log out are now in a menu behind your avatar, which shows your name and role.
- Confirmation popups have a new design, and deleting an account now asks you to type its name, with the option to close it instead.
- Screens now use the full window width on large displays.
- In the row view, accounts are now a table with column headers that you can click to sort.
- The menu on the left can be expanded to show names beside the icons, and stays as you left it.
- The screen shown when something goes wrong now has the Penzo logo, a clearer message and a reload button.
- The Accounts page has a new look. Accounts show as rows, or as cards if you choose that in Settings.
- Selecting an account opens a read-only view of it, with an Edit button, or Reopen if it is closed.
- An account can be closed or deleted from its edit form. Closing and reopening ask you to confirm.
- Closed accounts have a grey background, as cards and as rows.
- The accounts table has a Columns button to choose what it shows. Account numbers and sort codes are hidden until you tick them.
- Accounts can be searched and filtered by type, status, institution, country and currency, as rows or cards.
- Each profile now has its own theme, menu and account list choices.
- Pages show placeholder shapes while they load, instead of "Loading…".
- The "Who's using Penzo?" screen is now a split view with smaller, slimmer profile tiles and a short introduction to Penzo. More than three profiles are listed as rows.
- Forms explain missing or short values in Penzo's own style instead of the browser's popup.
- Dates are typed as dd/mm/yyyy or picked from Penzo's own calendar.
- Recovery keys are grouped and capitalised as you type.
- Mandatory fields are marked with an asterisk.
- Password fields have an eye button to show what you typed, in the app and in a browser.
- A plan limit is shown as soon as you choose to add a family or profile, marked with a Pro tag, with a friendlier upgrade message.
- The window and the app now show the Penzo icon.
- Your Penzo data file is now updated to the latest layout automatically when it is opened.
- Relicensed the project from the MIT License to the Apache License 2.0.

### Removed

- The add-ons list on **Settings > About**.
- The command line installers, Linux packages, Scoop and winget channels.
- The `penzo-cli` command line. Use the desktop app, the HTTP API or the Python library.

### Fixed

- Recognising merchants is much faster with Pro’s merchant list, when importing and adding transactions.
- **Go to Transactions** after importing a statement now opens the Transactions page.
- Calendars and dropdown lists in popups are no longer cut off.
- Typing a date now adds the `/` separators for you.
- `--dev` now runs on a free port instead of always using 5173.
- Activating Pro no longer shows an error while its categories are being added.
- The installed app now loads the add-ons the Pro setup puts beside it.
- A category still waiting for approval is now marked in the table, not only on cards.
- The Approve button for categories is now green, as it is for institutions.
- In the account menu, the hovered item no longer runs into the current page's highlight.
- Licenses can be activated again; they were rejected with “the trusted time is unavailable”.
- The recovery key cards under Settings show the required mark beside its label, with full-width fields and no divider line.
- Buttons no longer get a highlighted border when you hover over them.
- A thin dark line no longer shows down the left edge of the window on a second screen with different scaling.
- The "Banks & companies" menu item fits on one line and has a bank icon; Accounts now has a wallet icon.
- Opening a new data file from several programs at once no longer fails, and a failed update leaves it unchanged.
- The data file is no longer created in the current folder when the system data folder setting is empty.
- Family names and passwords with accented characters now match however they were typed.
- Invalid money amounts always report a money error, and restoring a deleted batch brings back everything deleted with it.

### Security

- The certificate for `--mode lan` now uses a stronger encryption key.
