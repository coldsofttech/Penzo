# Penzo

[![CI](https://github.com/coldsofttech/Penzo/actions/workflows/ci.yml/badge.svg)](https://github.com/coldsofttech/Penzo/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/Penzo)](https://pypi.org/project/Penzo/)
[![Python versions](https://img.shields.io/pypi/pyversions/Penzo)](https://pypi.org/project/Penzo/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![License](https://img.shields.io/github/license/coldsofttech/Penzo)](LICENSE)
[![Built with Cornea Shell](https://img.shields.io/badge/built%20with-Cornea%20Shell-blue)](https://github.com/coldsofttech/CorneaShell)
[![React](https://img.shields.io/badge/React-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white)](https://vite.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![PyInstaller](https://img.shields.io/badge/PyInstaller-installer-blue)](https://pyinstaller.org/)
[![NSIS](https://img.shields.io/badge/NSIS-Windows%20setup-blue)](https://nsis.sourceforge.io/)

A ready-to-use starting point for public Python tools that come with a library, an HTTP API and a desktop window. The window runs a React app on Windows, hosted by [Cornea Shell](https://github.com/coldsofttech/CorneaShell). It also includes automated testing, linting, one-step releases to PyPI, and the community and security files a public repository needs.

Website: [features, Free and Pro, and install steps](https://coldsofttech.github.io/Penzo/).

## What you get

- A desktop window (Windows) with an example React app that talks to Python, started with `penzo-desktop`
- An HTTP API you can also run on its own, on any system
- A separate typed library, so your logic is reused by the API and the window
- Fast, reproducible setup with [uv](https://docs.astral.sh/uv/)
- Linting, formatting and type checking before every commit and in CI
- Automated tests on Python 3.11 to 3.15 (Ubuntu) and 3.11 (Windows and macOS)
- Publishing to PyPI when you create a GitHub release, with no stored tokens
- Contribution, conduct, support and security-reporting guidelines
- Issue forms, a pull request template and automated dependency updates

## Getting started

1. Click **Use this template** on GitHub and create your new repository.
2. Run the **Init** workflow from the Actions tab, giving it a short lowercase name (for example `acme`) and a display title, and merge the pull request it opens. This fills in your owner and repository name and renames the example packages and commands to yours.
3. Set the publisher name of the desktop app in `packages/desktop/installer/build.toml`. Then replace the example React app, API routes, window action and icon with your own, and the Penzo logo, installer icon and wizard images in `brand/`.
4. Add your contact details in `CODE_OF_CONDUCT.md`, delete `.github/workflows/init.yml`, and replace this description.
5. Apply the repository protections to your repository.
6. Install dependencies and commit checks:

   ```bash
   uv sync
   uv run pre-commit install --hook-type pre-commit --hook-type post-commit
   ```

## Installation

The Python package gives you the library. Requires Python 3.11 or newer. Add it to your project with uv:

```bash
uv add Penzo
```

Or with pip:

```bash
pip install Penzo
```

For the desktop window, download the Windows setup (or the portable zip) from the [releases page](https://github.com/coldsofttech/Penzo/releases), where each file has a checksum in `SHA256SUMS.txt`. Setup asks you to accept the licence agreement and installs for you or for everyone.

The window needs Windows 10 or 11 with the Microsoft Edge WebView2 runtime, which is already installed on current versions. You do not need Node to use the installed tool.

## Usage

```bash
penzo-desktop
```

`penzo-desktop` opens the app window. A bar of icons on the left takes you to Home, Accounts, Transactions, Banks & companies (only the admin can change it), and, for the admin, Profiles; hover over an icon to see its name. Settings is grouped into Family, Display, License and About tabs; Family (which holds the recovery key) and License are for the admin. About shows the version and your plan. Your avatar at the bottom opens a menu with your name and role, My profile, Plans & features for the admin (**Upgrade to Pro** on the Free plan), the light or dark theme (your choice is remembered), Settings and Log out. Home will show balances and spending once statements can be imported.

The home page banner greets each profile: juniors get drawings and lines that suit their age, and everyone gets a birthday drawing on their birthday.

In Python, many transactions can be added to an account in one step.

To try the app without touching your own data, run `penzo-desktop --demo` for an empty app, or `penzo-desktop --demo data` for one filled with your own sample family and accounts from a `.demo-data.json` file ([how to write it](packages/desktop/docs/guides/demo-data.md)). The terminal shows who to sign in as; the password is the one in your file. Everything you do in a demo is deleted when you close it.

On other systems `penzo-desktop` explains that the window needs Windows; the library and the API work everywhere.

### Using Penzo from your phone or another computer

With Pro, adults can open **Remote** from the account menu and share Penzo while it is open on this computer. Other devices only need a browser (and Tailscale, if you choose it), and sign in with a profile’s password.

| Choice | Who can reach Penzo | You need |
| --- | --- | --- |
| LAN | Devices on your Wi-Fi or network | Nothing else. The browser warns about the certificate the first time: compare its fingerprint with the one Penzo shows. |
| Tailscale | Your own Tailscale devices | [Tailscale](https://tailscale.com/download), signed in on this computer and on each device, with HTTPS certificates switched on. |
| Cloudflared | **Anyone on the internet** with the address | [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/) on this computer. The address changes every time. |

The page shows the address and a QR code, and by default a pairing code that a device must enter before it sees anything. Without the code, anyone who has the address can create a family, see family and profile names and try passwords. Closing Penzo ends every connection. LAN uses port 8765; if Windows asks about the firewall, allow private networks only.

### Using Penzo as a library

Money amounts are available straight from the package:

```python
from penzo import Money, MoneyError
```

See the [API README](packages/api/README.md) to run the API on its own.

> After renaming the commands, update the examples above. Once you have written your tool's real behavior, replace this example with a short walkthrough.

## Family profiles and sign-in

When you create a family you also give your own name and date of birth (you must be 18 or over). That is the first profile and the family's **admin**, and your password is the family password.

To sign in, choose your family, pick your profile on the "Who's using Penzo?" screen and enter your password. Names and pictures of profiles are visible before signing in, to anyone who can reach Penzo; everything else is encrypted.

The **Profiles** screen follows your rows or cards choice; each profile's actions are in its menu. The admin adds profiles, each with a date of birth. Penzo shows a temporary password for each, and that person chooses their own the first time they sign in. The admin can reset a forgotten password the same way. Everyone can change their own name and avatar (10 to choose from on the free plan, 20 with Pro) on **My profile**, and their password, also there. Adults can also change their date of birth and tax region. Only the admin sees the **Profiles** screen and manages profiles, family settings and the recovery key.

Profile passwords control who can do what in Penzo. They do not encrypt each person's data separately.

### Deleting a profile or the family

Deleting a profile takes two steps. **Delete** in its menu archives it: nothing is erased, and it can no longer sign in. The admin can do this for anyone but themselves, and an adult can delete their own from **My profile** by entering their password, which signs them out. The admin then chooses **Restore**, which needs a free place on your plan, or **Delete permanently**. Restoring resets the password: you get a temporary one to pass on, and they choose their own when they next sign in.

Deleting permanently erases the person's name, date of birth, sign-in and settings, and cannot be undone. If they have accounts, you choose whether to move them to another profile or delete them, with their statements and transactions. Banks, merchants, categories and rules they added that the admin approved stay with the family. Ones never approved are erased, or move with the accounts.

To delete the whole family, the admin goes to **Settings › Family › Delete family** and enters the family password. Every other profile, including archived ones, must be permanently deleted first.

Both offer to export your data first. Files you exported are never touched.

## Main currency

The admin can choose the family's main currency in **Settings > Family**. Until then it is the currency of the main tax region. New accounts use it when their country has no usual currency, and **Spending by category** starts on it when you have spending in it, unless you choose another in the widget. Accounts and transactions always show in their own currency; nothing is converted unless you choose a currency under **Show in** (Pro).

## Month start day

If your money month does not start on the 1st, for example because you are paid on the 25th, the admin can choose the day (1 to 28) in **Settings > Family > Month starts on day**. Month, quarter and year periods across Penzo then count from that day. A month is named after the month it starts in.

## Reporting

**Reporting** shows what came in, went out and was left for a month or a year, with spending by category or by merchant; choose a category to see its subcategories, or a merchant to see its categories. Each currency is shown on its own. Transfers between your own accounts are not counted, and a linked refund reduces the spending it belongs to. The admin can switch between their own figures and every profile's.

With Pro, you can also report on a **day**, **week** or **custom** range, see your money in and out by week, month or year on the **Calendar** tab, and view spending as a donut, pie, bar, column, treemap, trend or stacked chart on the **Charts** tab, opening categories into subcategories and merchants. You can also group every tab by account. The **Spending chart** home widget shows the same charts; its **⋮** button sets the chart type, whether it groups by categories or merchants, and the currency, and for donut and pie whether **Show details** lists the amounts below the chart. The admin can choose the day weeks start on in **Settings > Family > Week starts on**. **Plans & features** lists what Free and Pro include.

## Currencies and exchange rates (Pro)

**Several currencies in one account.** Edit an account and use **Add other currencies**, optionally with an opening balance and date for each. The account then shows a balance for each currency. When you add a transaction, choose its **Currency**; when importing, choose the **Statement currency**. To exchange money inside one account, record a transfer to the same account and choose the currency received. The account still counts once towards your plan. A currency with transactions cannot be removed.

**Show in.** On Transactions and Accounts, choose a currency under **Show in** to see converted totals, and converted amounts beneath the originals. **Original currencies** is the default, and each profile's choice is remembered. Each transaction is converted at the rate on its date, or the latest one before it; balances use today's rate. Amounts with no rate are named and left out of the total.

**Regular payments.** With Pro, **Regular payments** (`Ctrl+Shift+G`) keeps your subscriptions, bills, rent, mortgage, loans and insurance, and money that comes in regularly, such as rent received, interest or pay. One list shows both, with **Money in** and **Money out** columns, and the cards show what is left over. Add one yourself, or accept a suggestion made from payments that repeat; nothing is added by itself. Each has a category, how often it is paid (weekly to yearly, including half-yearly, and monthly in chosen months only, such as council tax over ten), and what happens when the date falls on a weekend. Penzo links your imported transactions to it, tells you when the amount changes (unless you mark it as varying) and when a payment is missed, and shows monthly and yearly totals, also under **Reporting**. Add the **Upcoming payments** and **Amount changes** widgets to Home. Bank holidays are not taken into account. If Pro ends, your regular payments can still be read. To link a payment Penzo did not match, choose **Link to regular payment** from its menu on **Transactions**; a regular payment’s own **Transactions** lists what is linked, where you can unlink any.

**Missing items.** With Pro, the **Missing items** widget on Home lists missed regular payments and money not received, and each of your accounts that has a month with no statement; choose an account name to open **Accounts**. In **Track** mode you can mark a month as nothing to import. Add it with the gear and then **+**.

**Currency widgets.** On Home, open the gear, then **Add widget**, and pick **Currency overview** (balances, money in and out) or **Net worth** (what you own less what you owe, and how it moved over the period) (Pro). Each widget's settings choose its currency, period and size.

**Rates.** The admin sets them for the family under **Settings > Family > Exchange rates**, for each pair of currencies: **Automatic**, **Fixed** (one rate for every date) or **Manual** (your own dated rates, each applying until the next). Nothing goes online until a pair is set to Automatic. Penzo then asks [Frankfurter](https://frankfurter.dev) for the dates it needs, sending only currency codes and dates, and saves the rates for offline use.

Reference rates are for information only and can differ from what your bank charges.

## Accounts

Each profile adds its own accounts on the **Accounts** screen: a type, a nickname, a country, a bank or company and a currency. Cash and other accounts can leave the country, bank and company out. An optional **Details** section holds numbers such as the account number and sort code, IFSC or routing number. The country starts as your tax region; choose another for an account held abroad. Numbers are checked as you type: UK, Indian and US account numbers follow their own rules, IBAN countries need a valid IBAN, and other countries accept 4 to 34 letters or digits. A preview of the account's card updates as you type, and an empty list offers quick starts for current, savings and cash accounts. In the account list, account and card numbers show only their ending while details are shown, and nothing while they are hidden. Accounts are private to their profile, except that the family admin can see them too, but not change them. For the admin, an **Own** / **All profiles** switch beside **Filters** chooses whose accounts are listed; it starts on **Own** and remembers the last choice. On **All profiles**, each account shows its owner's **User name**, which **Filters** can narrow.

If your bank or company is not listed, you can still type its name. The family admin sees new names under **Pending approval**, reached from the count at the top of that screen, with their country and which profiles use them, and can approve each one, merge it into a listed bank or company, or dismiss it. With Pro, you can handle several at once: tick them (or the box at the top for all on the page) and choose **Approve selected**, **Merge selected** or **Dismiss selected**; any that can't be done stay ticked, with the reason. A **Notifications** bell in the menu tells the admin when names are waiting, counting the unread ones; handled ones stay in the list as history. The full page is a table showing when each was added, which you can search, filter, sort, page through and choose columns for. The admin can also add it on the **Banks & companies** screen, where it stays visible to the admin only until approved, and later rename it or delete it. That screen looks and works like Accounts: it follows your rows or cards choice, and you can search, filter by kind, country or source, sort and choose columns. Built-in entries are marked **System** and can only be viewed; yours are marked **User**.

The free plan includes 15 built-in banks and companies, with automatic reading of their statements, and 5 of your own for each family. Pro adds more built-in ones, with their statement formats, and has no limit on your own. Anything already in use keeps working, for example after a Pro licence ends.

Both Accounts and Banks & companies show 10 entries to a page, in rows or cards. Pick 25, 50 or 100 under the list for now, or set your default in **Settings**.

To add transactions, press **Import statement** on **Accounts**, or on an account's own page, and follow four steps. **File**: choose a CSV or digital PDF file of up to 10 MB and the account; Penzo preselects it when its account number is in the file. With Pro you can choose several files at once: each goes through the steps in turn, you can skip any, saved files stay saved, and a list at the end shows what was imported. With Pro you can choose several files at once: each goes through the steps in turn, you can skip any, saved files stay saved, and a list at the end shows what was imported. **Columns**: files from the main UK, India and US banks are recognised from the account's bank and the file's headings, including a separate Dr/Cr column. Check which column holds what, against the first rows of your file, and save the choice as a statement format, for that bank and account type or for any; a warning shows when the choice would not apply to the account you are importing into. Next time, a file with the same headings is read with your saved format and opens at **Review**; a format for the account's bank is used before one for any bank, and the back button takes you to **Columns** to change them. A saved format is used before the recognised bank layouts. Everyone in the family can use saved formats; juniors cannot create them, and only the creator or the admin can change or delete one. The admin can also rename and delete them under **Banks & companies**. **Review**: edit, add, remove, leave out or search rows, with money in and out, and the opening and closing balance when the file has a balance column. With Pro, a warning shows when the balances do not add up, and marks the first such row. **Import**: check the totals and press **Import**. With Pro, the result also shows whether the file's balances add up, and the first line that does not; a file without a balance column is not checked. While a file is being read or saved, a progress bar shows with **Cancel**; a cancelled import saves nothing, and leaving the page cancels it. Nothing is saved before you press **Import**, and rows the account already has are left out: matched by the bank's transaction ID when you choose that column, otherwise by date, amount and description. Penzo keeps an encrypted copy of each file you import on this computer. With Pro (the **Statements** add-on), press the paperclip on an imported transaction, or choose **View statement** in its menu, to open it; you can do this when every account that file was imported into is yours, and the admin can open any. A password-protected PDF asks for its password, which you can choose to remember for that account; **Forget it** removes it. If a PDF's dates have no year and nothing in it says which, Penzo asks which year the statement ends in. A PDF that covers several accounts, such as a Monzo statement with its Pots, asks which **Section of the file** to import; to load them all, import the file once for each account. Scanned PDFs, which are pictures of pages, cannot be read. PDF layouts differ a lot, so check the rows before importing.

**When a statement is not read correctly (Pro).** Choose a file on the import screen, then **Create a masked sample for support**. Names, numbers and references are replaced with other letters and digits of the same length, while dates, single letters, column headings and section titles are left. Highlighted words are masked: choose any word to mask or unmask it. **Save sample** writes the file to your computer and shows the address to email it to. Penzo sends nothing itself. Read the sample through before you send it.

An account’s page shows its latest balance with the date it stands at, and under **Statements** each file imported into it, with its period and number of transactions. With Pro (the **Statements** add-on) you can open or undo a statement from there, and see the months with no imported transactions; under **Settings > Display**, each profile chooses **Off**, **Warn** (the default) or **Track**, which also lets you mark a month as having nothing to import.

Close an account to keep its history, or delete it to remove it with its statements and transactions; Penzo’s copies of those statement files are deleted for good. The free plan includes these open accounts per profile:

| Type | Adult | Junior |
|---|---|---|
| Current | 1 | 0 |
| Savings, cash, digital wallet and other (together) | 2 | 1 |
| Credit card or finance | 1 | 0 |

Accounts over the limit, for example after a Pro licence ends, are read-only but never hidden. When a junior turns 18, saving their profile asks to make them an adult; the free plan has room for 2 adults, so more needs Pro. See [Deleting a profile or the family](#deleting-a-profile-or-the-family).

## Home

**Getting started** sits at the top until you have done your first steps: add profiles (the admin only), add an account, import or add transactions, and correct one merchant or category. Each step opens the page where you do it. Once all are done it goes for good.

**Notifications** lists what Penzo has to tell you, such as approvals waiting, updates (for the admin) and accounts with no opening balance. Choose one to open the page that deals with it; it goes once it no longer applies. The widget lists the top 5, or the top 10 if you choose that in its settings.

**Plan usage**, on the Free plan, shows how much of each limit you have used. The admin can go from it to **Plans & features**.

Plan usage is for the admin only, and **Transfers to review** is offered with Pro. New profiles start with both widgets. If you have already arranged your page, add them with the gear and then **+**.

**Recent transactions** lists your latest 5 or 10, from all accounts or one; choose a row to go to **Transactions**. It takes the place of Recent activity.

**Account balances** (add it with **+**) shows each open account and what it holds, or what a card owes; choose one to open it. Order it by balance or name and pick which accounts it shows. Pro adds how each balance moved over the period, and grouping by bank or company with subtotals.

**Transfers** (add it with **+**) shows what you moved between your own accounts in the period: the total and the latest, each opening its transaction. Pro adds totals for each pair of accounts.

The admin can show the whole family's in all three, and amounts stay hidden until you turn on **Show details**.

**Summary** shows income, spending, what is left and the top three categories together; add it with the gear and then **+**.

**Money in / Money out** shows what came in, went out and was left over the period, as totals, or by account or bank; Pro adds a monthly trend, top categories and merchants, and compares each figure with the period before. Set a card to money in, money out or both, and add a second one if you like. To add a widget, use the gear and then **+**.

**Total balance** adds up your open accounts, one total for each currency, broken down by account type; choose a type to see its accounts. Its **⋮** button can show just the total, your top 3 or 5 accounts or all of them, choose which accounts count, and set the size and currency; the admin can include the whole family. Accounts without an opening balance are left out, and credit card debt is subtracted.

Choose each widget's size in its settings: Square (1 × 1), Tall (1 × 2), Wide (2 × 1), Large (2 × 2) or Full width (3 × 2). A size is the most a widget takes: with less to show it is shorter. With more, it shows only what fits and **View all** opens the page with everything.

A banner greets you by name, with a picture and a short line that follow the time of day, the season (worked out from your device's time zone), weekends and month ends, a few fixed holidays such as New Year and Christmas, and your birthday.

The home page shows **Spending by category**: money out from your own accounts as a chart and a list, for the period you choose (the last 30 days to start). Choose **Custom**, last in **Period**, to pick your own **From** and **To** dates. Choose a category to see the same chart for its subcategories. The back arrow returns you. The **⋮** button sets the widget's size, period, currency, whether it shows the chart, the details or both, and whether it lists the top 3 or 5 categories, or removes it; with the chart alone, choose a slice to open its subcategories. the admin can also show the whole family's spending. Each profile's choices are remembered. Use the gear beside **Period** to arrange the page: remove widgets, add them back, and drag them into place (or focus a widget's move button and use the arrow keys). Transfers between your own accounts are not counted. Amounts show as •••• until you turn on **Show details**.

## Transactions

The **Transactions** page lists the money in and out of your accounts, newest first, with money in, money out and net for each currency. Search by anything about a transaction: description, merchant, note, category, account, bank, account or merchant type, profile, currency, amount (`36.54`) or date (`28/01/2026`, `Jan 2026`); with several words, each must match. You can also filter by account, category, merchant, date or amount; the totals follow what you filter. **Filters** also has ready-made periods under **Period** (such as today, the last 30 days, month to date or last quarter; weeks start on Monday unless your family chooses another day), **Money in or out**, and **Missing details** for transactions with no category or merchant. To see merchants and descriptions in separate columns, tick either one in **Columns**. Under **Settings > Display**, each profile can choose the colours for money in, money out and transfers; they start as green, grey and blue. With Pro, each profile can also pick there which currencies show these totals as cards; all do to begin with. Amounts are in their account's currency and are never converted.

**Add a transaction** records cash or anything no statement holds. Imported transactions get a category and merchant automatically; you can change both and add a note, but their date and amount stay as the bank gave them. You can reword a description too: Penzo keeps the bank's wording, shows it while you edit, and lets you restore it. You can delete any transaction, including a single imported one that was read wrongly: choose **Delete** in its menu. The confirmation shows how the account's balance will change, and importing the statement again brings the row back. Deleting the last row left from a statement also deletes Penzo's copy of its file. With Pro (the **Statements** add-on), **Undo import**, in an imported row's menu or right after importing, removes everything that statement added. Money in goes under income, neutral or excluded categories. Mark it as a **Refund** and it starts under **Income - Refunds**; pick a spend category instead to take it off that spending.

Switch on **Transfer** when you move your own money. Choose where it went under **To** (or where it came from under **From**). Pick one of your accounts and Penzo records both sides; deleting one deletes the other, though an imported transaction is only unlinked. Or pick or type a name for someone or somewhere else; that is filed as **Sent to or from others** and still counts as money out or in. Linked transfers, and anything under **Between my accounts**, are left out of money in and money out.

When the two accounts use different currencies, enter the amount received or the exchange rate and Penzo fills in the other. You can add a fee in the sending currency. It is part of the amount sent: send £1,000 with a £5 fee and £995 is converted. It is also listed on the sending account as its own **FX fee** entry, under Transfers, linked to the transfer both ways. That entry only records the fee: it is shown muted and is left out of balances and totals. Change the fee on the transfer; deleting the fee entry removes the fee.

With Pro (the **Transfers** add-on), Penzo spots money leaving one account and arriving in another, including paying off a credit card. A button at the top of **Transactions**, and the **Transfers to review** home widget (add it with **+**), let you **Confirm** or **Dismiss** each pair; nothing is linked until you do, and a dismissed pair is not suggested again. Confirming keeps both entries, and deleting one later only unlinks the other. Sides can be up to 3 days apart; change that from 0 to 14 under **Settings > Display**. A card payment whose card isn't in Penzo is left out of money out. With family transfers turned on, money you sent to another profile's account is suggested to you too.

With Pro (the **Refunds** add-on), while adding money in, or on money you already received, choose **Link to a payment** to mark it as a refund or reimbursement of something you paid. It takes that payment's category and reduces your spending in the month it came back, instead of counting as money in, so a category can show a negative amount for a month. A payment can have several refunds, up to what you paid. Open the payment to see its refunds. **Unlink**, on either side, undoes a link.

The family admin can turn on **Enable transfers between family accounts** under **Settings > Family** (it is off by default). Then **To** also lists other profiles' accounts, by name and owner only. A transfer such as pocket money shows as money out for the sender and money in for the receiver, and is left out under **All profiles**. The receiver can change their note and category; only the sender can change or delete it. With Pro, tick several transactions to change their category, merchant or both at once; type a new merchant name if it is not listed, and whatever you leave as **Keep** stays as it is. The family admin can switch to **All profiles** to look, but not change.

## Export

Penzo asks where to save first, then prepares the file while you carry on using the app, and tells you when it is complete. One export runs at a time.

On the **Transactions** page, the **⋮** button beside **Columns** saves every transaction that matches your search and filters, in the order shown, to **CSV**. It uses the columns you have ticked, plus the currency. With Pro (the **Exports** add-on), it also saves to **Excel**, with a sheet of totals, and to **PDF**, with money in and out for each currency. After a licence expires, CSV still works. With **Regular payments**, each of these also has a **Regular payment** column, naming the one a transaction is linked to.

On the **Regular payments** page, the **⋮** button beside **Columns** saves the payments and income that match your search and filters, in the order shown, to **CSV**, or with Pro to **Excel** (a sheet for each) and **PDF** (a section for each). After a licence expires, CSV still works.

The family admin can choose **Export family data** under **Settings > Family**, then **CSV** or **JSON**, to save one zip of everything the family entered, for every profile: family settings, profiles, accounts, transactions, and your regular payments and regular income (also after a licence expires), and the banks and companies, merchants, categories and categorisation rules you added, with a file for each in the format you picked; a kind with no entries has no file. The statement files you imported are in its **statements** folder, as your bank sent them (a password-protected PDF keeps its password), and **statement_files** lists what each belongs to. Passwords, sign-in details, deleted records and what Penzo ships with are not included. The zip is not encrypted, so keep it somewhere safe.

## Opening balance

When you add or edit an account, under **Details**, you can give what it held, or what a card owed, at the end of a day. Penzo then shows the account's current balance: that figure plus the transactions dated after it, so importing older statements does not count them twice. The account's preview words it as a balance, overdrawn, owed or in credit. Leave it blank and the preview shows the net of the account's transactions instead, which is not necessarily what the bank says you have.

## Categories

Penzo comes with a list of categories for household money, each with an icon that you can choose
for your own. You can add, rename and remove them,
add your own merchants, each with an optional type such as Shop or Utility (each with its own icon), and write rules that
choose a category. Penzo already recognises 40 common UK, India, US and global merchants (`Merchant` in Python), and the
free plan lets you add 5 of your own. Filter merchants by region, and pick Region from the columns. Pro recognises many more and has no limit.
Pick **Keywords** from the columns to see the words that recognise each merchant on a statement. Pro adds your own
(up to 20 a merchant) when you edit one; those that come with Penzo can't be changed. Whatever you add, as the admin or a
family member, is yours alone until the admin approves it for everyone.

In the desktop app, open **Categories** in the menu, or **Merchants** to search every merchant, built in (System) or your own (User).
You can edit the built-in ones but not remove them. The admin reviews what was added under
**Pending approval**, or from the notification, one at a time or, with Pro, several ticked together. Each needs its own approval: approve a category
before its subcategories, and both before the merchants or rules that use them. On the categories page,
the **Categories** and **Subcategories** tabs list one kind at a time. For code, see the
Python guides for [categories](packages/core/docs/guides/python/categories.md),
[merchants](packages/core/docs/guides/python/merchants.md) and [rules](packages/core/docs/guides/python/rules.md).

With Pro, **Rules** in the menu, under Categories, opens your rules: search and filter them, change the order
they are tried in, and forget what Penzo learned from your corrections. Rules waiting for the admin's approval are reviewed on their own page, opened from the count at the top of Rules.

When you remove a category of your own, you choose where its transactions go (Uncategorised to start), and its rules move with them. If you choose Uncategorised, its rules are removed. A removed subcategory's transactions and rules move to its category.

The free plan includes Income, Housing, Utilities, Groceries and Transport, plus Transfers, Cash and Other, with 5 categories of your own and up to 5 subcategories in each. Pro adds more categories and has no limit.
The free plan can choose from 40 category icons and 10 profile avatars; Pro unlocks the rest. In Python, you can choose them by name or as `Icon` and `Avatar` members, with `ProIcon` and `ProAvatar` for the Pro ones. Banks and companies work the same way, as `Institution` and `ProInstitution`.

### Rules and learning (Pro)

With Pro, the menu has a **Rules** page. A rule can look at the merchant, words in the description (and words meaning the same), words to leave out, the amount, money in or out, the account, its type or owner, the currency, the date and the merchant type. It chooses the category and can also rename the merchant, link a transfer with another account or mark the transaction for review. Your rules are tried from the top, and always win over what Penzo has learned. A rule is added or edited on its own page: a live preview beside the form shows the rule as a picture with the transactions it matches, and **Help** explains each field with examples. The family admin can name any profile's account. After saving you can apply the rule to past ones; those you categorised yourself are left alone.

When you change a transaction's category, Penzo remembers it for that merchant (after two matching changes for suppliers that sell several things) and offers to update earlier transactions. Money back from a shop takes the category of what you bought. Without Pro your rules and learned choices are kept but not used.

## Help

**Settings > Help** has a searchable user guide, which works offline, and the list of keyboard
shortcuts. Press F1 to open it at **Getting started**. With Pro, each add-on adds its own topics.
At the bottom, under **Legal**, are **Your data and privacy** and **Terms**.

> Penzo is not financial advice. Totals, categories and exchange rates are for information only, so
> check your statements before you rely on them. Read the
> [privacy statement](https://coldsofttech.github.io/Penzo/privacy.html) and
> [terms](https://coldsofttech.github.io/Penzo/terms.html).

## Updates

New bank profiles can reach you without a new version of Penzo. When you sign in as the admin,
Penzo checks for them and for new releases, and asks before installing anything. Turn the check
off, or run it yourself, under **Settings › About**. Nothing about you or your money is sent, and
every update is signed and verified before it is used.

From Python, use `client.feed.check()` and `client.feed.install()`.

## Licenses and add-ons

The admin can compare Free and Pro on the **Plans & features** page, opened from the avatar menu.

The family admin sees **License** under Settings, on its own tab. With add-ons installed, paste your license key or
choose the license file, then select **Activate**. Without them you can still request a license. One license covers the whole computer.

To get one, select **Request a trial** or **Request Pro** and email the text shown. Nothing is sent
for you. When a license is removed or expires, you go back to the Free plan.

The **License** tab shows how many days are left. A banner also appears 30 days, 7 days and on the last day before it ends;
close it and it returns at the next of those.

The packages the desktop app ships are listed in [docs/THIRD_PARTY_LICENSES.md](docs/THIRD_PARTY_LICENSES.md).

## Diagnostics

If something goes wrong, open **Settings › About**, select **Run diagnostics**, then copy or save the report to send with
your problem. It has versions, your plan and health checks, and no money or personal details.

## Logs

Penzo keeps log files on this computer only, to help find problems. Money, names and passwords are not written to
them, and nothing is sent anywhere. On Windows they are in `%LOCALAPPDATA%\ColdSoft Technologies\Penzo\logs\`.

An admin can change these under **Settings › Family › Logs**:

- **Log mode:** Off, Errors only, Normal (the default) or Debug.
- **Keep logs for:** 14 days by default.
- **Space for logs:** 50 MB by default; the oldest files are deleted first.

## Development

```bash
git clone https://github.com/coldsofttech/Penzo.git
cd Penzo
uv sync
npm ci --prefix src/penzo_ui/ui
npm run build --prefix src/penzo_ui/ui
uv run python -m penzo_ui
```

See the [development guide](docs/development.md) for testing, hot reload, linting and releasing.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

Released under the [Apache License 2.0](LICENSE).
