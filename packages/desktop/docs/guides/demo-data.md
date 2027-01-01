# Demo data

`penzo-desktop --demo data` opens the app in a temporary data folder, filled from a JSON file of your
own. Everything is deleted when the app closes.

The app reads `.demo-data.json` from the folder you run it in. To use another file:

```console
penzo-desktop --demo data --data-file <path>
```

With no file, the demo starts empty. A file that cannot be read, or that Penzo does not accept, stops
the app with a message saying why.

`.demo-data.json` is ignored by git. The terminal shows the family and profile names to sign in with; the
password is the one in your file. Use made-up values, never real ones.

## A Pro demo

Add `"license"` with the path of your Pro licence file, relative to the data file. The licence is
installed in the demo folder before anything else, so the Pro limits and content apply. The Pro
add-ons must be installed. Keep this in a second file and choose it when you start:

```console
penzo-desktop --demo data --data-file .demo-data-pro.json
```

Files named `.demo-data*.json` and `*.lic` are ignored by git. A large file takes longer to open.

## Example

Copy this to `.demo-data.json` and change it as you like.

```json
{
  "family": "Demo Family",
  "password": "penzo-demo-password",
  "institutions": [
    { "name": "Penzo", "kind": "bank", "country": "GB" },
    { "name": "Riverside Credit Union", "kind": "building_society", "country": "US" }
  ],
  "categories": [
    { "name": "Pets", "subcategories": [{ "name": "Pet food" }, { "name": "Vet" }] },
    { "name": "Side hustle", "type": "income", "subcategories": [{ "name": "Freelance" }] },
    { "name": "Groceries", "subcategories": [{ "name": "Farm shop" }] }
  ],
  "merchants": [
    { "name": "Paws and Claws", "category": "Pets", "subcategory": "Pet food", "region": "uk" },
    { "name": "Hillside Vets", "category": "Pets", "subcategory": "Vet", "region": "uk" },
    { "name": "Green Acre Farm", "category": "Groceries", "subcategory": "Farm shop" },
    { "name": "Brightdesk Studio", "category": "Side hustle" }
  ],
  "admin": {
    "name": "Alex",
    "age": 40,
    "accounts": [
      {
        "name": "Everyday",
        "type": "current",
        "currency": "GBP",
        "institution": "Monzo",
        "country": "GB",
        "sort_code": "04-00-04",
        "account_number": "12345678",
        "transactions": [
          { "description": "Salary", "amount_minor": 320000, "day_of_month": 25, "category": "Income" },
          { "description": "Rent", "amount_minor": -120000, "day_of_month": 1, "category": "Housing" },
          { "description": "Electricity bill", "amount_minor": -8500, "day_of_month": 5, "category": "Utilities" },
          { "description": "Weekly shop", "amount_minor": -9200, "day_of_month": 12, "category": "Groceries" },
          { "description": "Vet check-up", "amount_minor": -6500, "days_ago": 40, "merchant": "Hillside Vets", "category": "Pets", "subcategory": "Vet" },
          { "description": "Farm shop veg box", "amount_minor": -2400, "days_ago": 9, "merchant": "Green Acre Farm", "category": "Groceries", "subcategory": "Farm shop" },
          { "description": "Design work", "amount_minor": 45000, "days_ago": 200, "category": "Side hustle", "subcategory": "Freelance" },
          { "description": "Pet food", "amount_minor": -3200, "days_ago": 3, "merchant": "Paws and Claws", "category": "Pets", "subcategory": "Pet food" }
        ]
      }
    ]
  },
  "members": [
    {
      "name": "Sam",
      "type": "adult",
      "age": 38,
      "avatar": "bird",
      "accounts": [
        {
          "name": "Rainy day",
          "type": "savings",
          "currency": "INR",
          "institution": "HDFC",
          "country": "IN",
          "ifsc": "HDFC0001234",
          "account_number": "50100123456789",
          "transactions": [
            { "description": "Interest", "amount_minor": 45000, "day_of_month": 28, "category": "Income" },
            { "description": "Monthly saving", "amount_minor": 2500000, "day_of_month": 2, "category": "Income" },
            { "description": "Groceries", "amount_minor": -450000, "day_of_month": 10, "category": "Groceries" },
            { "description": "Flight tickets", "amount_minor": -3800000, "days_ago": 420, "category": "Transport" },
            { "description": "Gift for family", "amount_minor": -500000, "days_ago": 60, "category": "Other" }
          ]
        }
      ]
    },
    {
      "name": "Riley",
      "type": "junior",
      "age": 10,
      "avatar": "bug",
      "accounts": [
        {
          "name": "Piggy bank",
          "type": "cash",
          "currency": "GBP",
          "country": "GB",
          "transactions": [
            { "description": "Pocket money", "amount_minor": 1000, "day_of_month": 1, "category": "Income" },
            { "description": "Sweets", "amount_minor": -250, "day_of_month": 15, "category": "Groceries" },
            { "description": "Birthday money", "amount_minor": 3000, "days_ago": 300, "category": "Income" },
            { "description": "Comic book", "amount_minor": -599, "days_ago": 20, "category": "Other" }
          ]
        }
      ]
    }
  ]
}
```

## Fields

`?` marks a field you can leave out.

| Object | Fields |
| --- | --- |
| The file | `license`?, `family`, `password`, `admin`, `members`?, `institutions`?, `categories`?, `merchants`? |
| `admin` | `name`, `age`, `accounts`? |
| A member | `name`, `type` (such as `adult` or `junior`), `age`, `avatar`?, `accounts`? |
| An institution | `name`, `kind` (such as `bank`), `country`? |
| A category | `name`, `type`?, `icon`?, `subcategories`? |
| A subcategory | `name`, `icon`? |
| A merchant | `name`, `category`, `subcategory`?, `type`?, `region`? |
| An account | `name`, `type`, `currency`, `institution`?, `country`?, `account_number`?, `sort_code`?, `ifsc`?, `routing_number`?, `card_ending`?, `email`?, `opening_balance_minor`?, `opening_date`?, `transactions`? |
| A transaction | `description`, `amount_minor`, `days_ago` or `day_of_month`, `months`?, `merchant`?, `category`?, `subcategory`?, `note`? |

- Every profile signs in with the same `password`.
- An account `type` is `current`, `savings`, `credit`, `wallet`, `cash` or `other`. Which other
  fields it needs depends on the type, as in the app.
- `opening_balance_minor` is in the smallest unit (pence, cents), and `opening_date` is written
  `YYYY-MM-DD`.
- A category `type` is `spend` (the default), `income`, `excluded` or `neutral`. To add
  subcategories to a built-in category, give its `name` and `subcategories` only.
- A merchant's `category` and `subcategory` are names, built-in or from this file.
- Banks and companies, categories and merchants in the file wait for the admin's approval, as when
  added in the app. A bank or category another member's sample data uses is approved for you.
- A transaction's `amount_minor` is negative for money out. Its date is counted back from today, so
  the data stays recent: `days_ago` adds it once, and `day_of_month` (1 to 28) adds it every month
  for `months` months (24 if left out).
- The limits of your plan apply. On Free that is 5 categories of your own, 5 subcategories and
  5 merchants.

## Rules and regular payments (Pro)

The admin and each member can also have `rules` and `regular_payments`. Both need a Pro `license`.

```json
"rules": [{ "text": "weekly shop", "category": "Groceries" }],
"regular_payments": [
  {
    "account": "Everyday",
    "name": "Rent",
    "amount_minor": 135000,
    "frequency": "monthly",
    "category": "Housing",
    "direction": "out",
    "day_of_month": 1
  }
]
```

A rule gives its `category` to transactions holding `text`. A regular payment names one of that
person's accounts; `amount_minor` is positive, and `direction` is `out` (the default) or `in`.
Both also take a `subcategory`, and a regular payment a `merchant`.
