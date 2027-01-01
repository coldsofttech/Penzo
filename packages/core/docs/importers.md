# Statement importers

Profiles for the Pro banks (American Express, Barclaycard, Bandhan, Ikano, Nationwide, Revolut,
Tide,
Santander, Starling, and MBNA's own card layout) and their sample files come with Penzo Pro, not
with this repository. Tables below that mention them describe what Pro reads. On the Free plan
such a file is read from its headings where possible, or you choose the columns.

## Reading order

`Importers.read` uses the mapping it is given, such as a saved statement format. Without one it
uses a bank profile, then automatic detection from the headings, and otherwise raises
`MappingRequiredError` so the columns can be chosen.

## Bank profiles

A profile says how one bank lays out its CSV files. They are data, one file for each bank (or
group of banks with the same layout) in
[`_profiles/data/<country>/`](../src/penzo/importers/_profiles/data/), and are checked against
the schema when loaded.

```toml
schema = 1
banks = ["HSBC"]          # names an account's bank may have; spaces and case are ignored
min_penzo = "0.1.0"

[[profile]]
account_types = ["current", "savings"]
header = ["Date", "Type", "Description", "Paid out", "Paid in", "Balance"]
date_format = "%d %b %y"
# Optional: decimal = ",", fill_dates = true, credit_values = ["CR"]

[profile.columns]        # date, description and amount, or debit and credit
date = "Date"
description = "Description"
debit = "Paid out"
credit = "Paid in"
balance = "Balance"      # optional, as are transaction_id and flag
```

- A file matches a profile when its headings are the same, in the same order, for the account's
  country and type. A heading that repeats is numbered by its position, such as `Dr / Cr (8)`.
- The profile of the account's bank is used. If the bank has none, profiles with the same
  headings must agree, and the date and decimal formats are worked out from the file.
- A file with no heading row has `headerless = true`. Its `header` names the columns by position,
  and `fixed = { Marker = "*" }` says what some always hold. It is recognised when every line has
  that many columns, the fixed values, a date and an amount.
- `flag` names a column that says whether `amount` is money in (`credit_values`) or out.
- `fill_dates` gives a row with no date the date of the row above.
- Every profile needs two sample files. A profile checked only against made-up samples is
  unverified.

PDF layouts, downloading newer profiles and exporting a saved format as a profile are not
supported yet.

## Test fixtures

Sample bank statements live in [`tests/fixtures/importers/`](../tests/fixtures/importers/),
laid out as `<country>/<bank>/<account type>.csv`.

- `country`: lower-case ISO code (`gb`, `in`).
- `bank`: lower-case bank name (`hsbc`, `santander`).
- `account type`: an id from `accounts.penzo.toml` (`current`, `savings`, `credit`).
  A second file of the same type takes a suffix, e.g. `current_quoted.csv`. A `_2.csv` file is a
  short second sample for the bank's profile.

Keep the data made up: no real names, sort codes or account numbers.

| File | Columns | Dates | Amounts |
|---|---|---|---|
| `gb/barclays/current.csv` | Number, Date, Account, Description, Amount, Balance | `01/09/2025` | one signed column |
| `gb/halifax/current.csv` | Transaction Date, Transaction Type, Sort Code, Account Number, Transaction Description, Debit Amount, Credit Amount, Balance | `01/09/2025` | debit and credit |
| `gb/hsbc/current.csv` | Date, Type, Description, Paid out, Paid in, Balance | `01 Sep 25` | paid out and paid in |
| `gb/natwest/current.csv` | Date, Type, Description, Value, Balance | `01/09/2025` | one signed column |
| `gb/natwest/current_statement.csv` | Date, Type, Description, Paid In, Paid Out, Balance | `01/09/2025`, some blank | paid in and paid out |
| `gb/monzo/current.csv` | 18 columns from Transaction ID to Money In, no balance | `01/09/2025` | signed `Amount`, also Money Out and Money In |
| `gb/nationwide/current.csv` | four preamble lines, then Date, Transaction type, Description, Paid out, Paid in, Balance | `01 Sep 2025` | paid out and paid in, with `£` |
| `gb/revolut/current.csv` | Type, Product, Started Date, Completed Date, Description, Amount, Fee, Currency, State, Balance | `2025-09-01 08:14:22` | one signed column |
| `gb/santander/current.csv` | Date, Type, Merchant/Description, Debit/Credit, Balance | `01/09/2025`, newest first | one signed column, with `£` |

The Barclays, HSBC and NatWest files leave some balance cells blank. HSBC and the NatWest statement
open with a brought-forward row that has no amount. In the NatWest statement, a row with a
blank date belongs to the date above it.

Nationwide and Santander are Windows-1252, not UTF-8. Santander ends with an arranged
overdraft line. Revolut includes `REVERTED` rows with no completed date or balance.

### How close to the real exports

The Monzo, Nationwide, Revolut and Santander files are generated, not copied from real exports.

- Monzo and Revolut: column names come from community posts; values are invented.
- Nationwide and Santander: the layout is **unverified**. Replace it if a real export differs.

### India

Each bank has `savings.csv` (personal) and `current.csv` (business) under `in/<bank>/`.
All are generated with invented names, references and account numbers, and cover
September 2025 to January 2026.

| Bank | Columns | Dates | Amounts | Around the table |
|---|---|---|---|---|
| `hdfc` | Date, Narration, Value Dat, Debit Amount, Credit Amount, Chq/Ref Number, Closing Balance | `01/09/25` | debit and credit, unused side `0.00` | nothing |
| `icici` | S No., Value Date, Transaction Date, Cheque Number, Transaction Remarks, Withdrawal Amount (INR ), Deposit Amount (INR ), Balance (INR ) | `01/09/2025` | withdrawal and deposit | preamble |
| `sbi` | Txn Date, Value Date, Description, Ref No./Cheque No., Debit, Credit, Balance | `1 Sep 2025` | debit and credit, lakh grouping (`1,23,456.00`) | preamble |
| `axis` | Tran Date, CHQNO, PARTICULARS, DR, CR, BAL, SOL | `01-09-2025` | DR and CR | preamble and footer |
| `kotak` | Sl. No., Date, Description, Chq / Ref number, Amount, Dr / Cr, Balance, Dr / Cr | `01-09-2025` | one column with a DR or CR flag, lakh grouping | preamble |

The Indian layouts are **unverified**: no official column list was found. Replace a file if a
real export differs. Kotak repeats the `Dr / Cr` header, once for the amount and once for the
balance.

### UK savings, and more current accounts

Every UK bank above has a `savings.csv`, using the same columns as its `current.csv`
(Santander's has no overdraft line). Lloyds, Ikano and Starling have both files:

| Bank | Columns | Dates | Amounts |
|---|---|---|---|
| `lloyds` | the same as Halifax | `01/09/2025` | debit and credit |
| `starling` | Date, Counter Party, Reference, Type, Amount (GBP), Balance (GBP), Spending Category | `01/09/2025` | one signed column |
| `ikano` | Date, Description, Money In, Money Out, Balance | `01/09/2025` | money in and money out |

All of these files are generated with invented data. Savings layouts are **unverified**,
as are Ikano's: its columns are made up, and it may not offer a UK current account.
Lloyds and Starling column names come from third-party sources.

## Credit cards

`credit.csv` sits under `<country>/<bank>/`. All are generated with invented data, and each
has purchases, refunds and monthly payments. A "positive" purchase means the file shows what
you owe; "negative" means it reads like a bank account.

| Files | Columns | Purchase |
|---|---|---|
| `gb/amex`, `gb/barclaycard`, `gb/barclays`, `gb/capitalone`, `gb/hsbc`, `gb/ikano`, `in/amex` | Date, Description, Amount | positive |
| `gb/halifax`, `gb/lloyds`, `gb/mbna` | Date, Date entered, Reference, Description, Amount | positive |
| `gb/natwest` | Date, Type, Description, Value, Balance, Account Name, Account Number | positive |
| `gb/santander` | Date, Card no., Description, Money in, Money out | Money out |
| `gb/nationwide` | preamble, then Date, Transactions, Location, Paid out, Paid in | Paid out |
| `gb/monzo`, `gb/revolut`, `gb/starling` | the same as the bank's current account | negative |
| `us/amex` | Date (`MM/DD/YYYY`), Description, Card Member, Account #, Amount | positive |
| `us/capitalone` | Transaction Date (`YYYY-MM-DD`), Posted Date, Card No., Description, Category, Debit, Credit | Debit |
| `in/hdfc` | Date, Transaction Description, Amount (in Rs.), Cr | blank `Cr` |
| `in/icici` | Date, Sr.No., Transaction Details, Reward Point Header, Intl.Amount, Amount(in Rs), BillingAmountSign | blank sign |
| `in/sbi` | Date (`01 Sep 25`), Transaction Details, Amount, Type | `D` |
| `in/axis` | Date, Transaction Details, Merchant Category, Amount (INR), Debit/Credit | `Debit` |
| `in/kotak` | Date, Transaction Details, Spends Area, Amount (Rs.), Dr/Cr | `Dr` |

Dates are `DD/MM/YYYY` unless shown otherwise.

- `us/capitalone` column names come from third-party sources. `us/amex` is partly supported:
  no source confirmed `Account #`.
- Every other card layout is **unverified**.
- Starling has no credit card, and Ikano's layout is made up. Both files are for testing only.
- `gb/barclays` duplicates the `gb/barclaycard` layout, as Barclaycard issues Barclays cards.
- MBNA is GB only here: its US business became part of Bank of America in 2006.

## Chase, Citi and Wells Fargo

No layout here comes from the bank's own documentation.

| Files | Columns | Source |
|---|---|---|
| `us/chase/credit` | Transaction Date, Post Date, Description, Category, Type, Amount, Memo | several third-party sources |
| `us/chase/current`, `savings` | Details, Posting Date, Description, Amount, Type, Balance, Check or Slip # | **unconfirmed** |
| `us/citi` | Status, Date, Description, Debit, Credit (money in is negative on card files) | third-party sources for cards; **assumed** for current and savings |
| `us/wellsfargo` | no heading row: date, amount, `*`, check number, description | third-party sources; **assumed** for credit |
| `gb/chase` | Date, Description, Amount for cards; Date, Description, Paid out, Paid in, Balance otherwise | **made up**: Chase UK documents no CSV export |

Citi has no profile for the UK, where it has left retail banking, or for India, where its
consumer business is now part of Axis Bank.

## Fixture tests

[`test_statement_fixtures.py`](../tests/unit/importers/test_statement_fixtures.py) reads every
sample file and compares it, row by row, with the golden file beside it
(`<file name>.golden.json`). Each row holds the date, description, amount and balance, with money
in minor units. A file with several accounts also names its `section`.

A row needs no correction only if all four match, and a missing or extra row counts against the
score. Every test run prints the share of such rows for each bank and account type, and fails if
one falls below its figure in [`accuracy.json`](../tests/fixtures/importers/accuracy.json).

To add a sample:

1. Add the file, and a line in `accuracy.json` if its bank and account type are new.
2. Draft the golden file: set `PENZO_DRAFT_GOLDEN=1` and run
   `uv run pytest packages/core/tests/unit/importers/test_statement_fixtures.py -k draft --no-cov`.
3. Check every drafted row against the sample. A draft is only what Penzo reads today, so correct
   any mistake in it. Existing golden files are never replaced.

If the importer cannot read a row correctly yet, keep the golden file right and lower that figure
in `accuracy.json`. Raise it again once the importer handles the row.
