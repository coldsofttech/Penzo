# Add accounts

Start with the [account types](README.md#account-types).

## With arguments

Give a nickname, a type and a currency, and for current, savings, credit and wallet accounts the
[country](#country). The institution is optional: pass a [`Institution`](../institutions/README.md)
member, the name of one your family's admin
[added](../institutions/own.md#add-your-own-institutions), or any other name.

```python
import penzo
from penzo.accounts import AccountType
from penzo.countries import Country
from penzo.money import Currency
from penzo.institutions import Institution

with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        accounts = session.accounts
        accounts.create(
            "Everyday",
            AccountType.CURRENT,
            Currency.GBP,
            institution=Institution.MONZO,
            country=Country.GB,
        )
        accounts.create(
            "Rainy day",
            AccountType.SAVINGS,
            Currency.GBP,
            institution=Institution.NATWEST,
            country=Country.GB,
        )
        accounts.create("Wallet", AccountType.CASH, Currency.GBP)

        for account in accounts.list():  # oldest first
            print(account.name, account.type, account.currency, account.institution)
```

A currency is a [`Currency`](../money.md#currencies) member or its ISO code, such as `"GBP"`.

## Country

Every account has the country it is held in, which can differ from where you pay tax. Pass a
[`Country`](../countries.md) member from `penzo.countries` (`.code` gives `GB`, `.full_name` gives `United Kingdom`) or its ISO 3166-1 two letter code, such as `"GB"` (the UK)
or `"FR"`. `country_codes()` lists them all.

Some bank numbers are used in one country only: `sort_code` in `Country.GB`, `ifsc` in `Country.IN`
and `routing_number` in `Country.US`.

Current, savings, credit and wallet accounts need it, as their interest and rules depend on it. Cash
and other accounts use your profile's tax region when you leave it out. Change it with `update`. It
does not choose the currency for you.

```python
# Inside the `with` block of the example above.
from penzo.countries import Country

accounts.create(
    "Home savings", AccountType.SAVINGS, Currency.INR, institution="HDFC Bank", country=Country.IN
)
```

## Account classes

Instead of separate arguments, you can pass `accounts.create` an object that describes the account.
There is one class for each type, asking only for what that type needs, and `AccountDetails` for any
type. All are imported from `penzo.accounts`.

| Class | Needs | Optional keywords |
| --- | --- | --- |
| `CurrentAccount`, `SavingsAccount` | name, currency, institution, `country` | `account_number`, `sort_code`, `ifsc`, `routing_number` |
| `CreditAccount` | name, currency, institution, `country` | `card_ending`, `account_number` |
| `WalletAccount` | name, currency, institution, `country` | `email` |
| `CashAccount` | name, currency | `country` |
| `OtherAccount` | name, currency | `institution`, `account_number`, `country` |
| `AccountDetails` | name, type, currency, and `country` for the four types above | `institution`, `country`, and the numbers its type allows |

[Account numbers](numbers.md) gives the format of each.

```python
from penzo.accounts import (
    AccountDetails,
    CashAccount,
    CreditAccount,
    CurrentAccount,
    OtherAccount,
    SavingsAccount,
    WalletAccount,
)
from penzo.countries import Country

examples = [
    CurrentAccount(  # UK
        "Everyday",
        Currency.GBP,
        Institution.MONZO,
        sort_code="04-00-04",
        account_number="12345678",
        country=Country.GB,
    ),
    SavingsAccount(  # India
        "Rainy day",
        Currency.INR,
        Institution.HDFC,
        country=Country.IN,
        ifsc="HDFC0001234",
        account_number="50100123456789",
    ),
    CurrentAccount(  # US
        "Checking",
        Currency.USD,
        Institution.CHASE,
        country=Country.US,
        routing_number="021000021",
        account_number="000123456789",
    ),
    CreditAccount(
        "Card",
        Currency.GBP,
        Institution.BARCLAYS,
        card_ending="1005",
        country=Country.GB,
    ),
    CashAccount("Wallet", Currency.GBP),
    WalletAccount(
        "Online shopping",
        Currency.GBP,
        Institution.MONZO,
        email="asha@example.com",
        country=Country.GB,
    ),
    OtherAccount("Gift card", Currency.GBP, account_number="GC1234"),
    AccountDetails(
        "Joint",
        AccountType.CURRENT,
        Currency.GBP,
        institution=Institution.HSBC,
        sort_code="40-00-00",
        account_number="87654321",
        country=Country.GB,
    ),
]

with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        card = session.accounts.create(examples[3])  # returns the saved Account
        print(card.name, card.type, card.institution)  # Card credit Barclays
        print(card.card_ending)  # 1005
        session.accounts.delete(card.id)  # keeps room for the examples below
```

Leaving the institution out of `CurrentAccount`, `SavingsAccount`, `CreditAccount` or `WalletAccount`
raises `TypeError`, and so does leaving out `country`; an empty one raises `AccountError`. `create` checks the other details and the
plan limits.

Next: [Account numbers](numbers.md)
