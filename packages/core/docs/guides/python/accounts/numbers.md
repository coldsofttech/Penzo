# Account numbers

Each class takes optional numbers, used to match an imported statement to its account. All are
keywords, and `AccountDetails` accepts any that suit its type.

## Keywords

| Keyword | For | Format |
| --- | --- | --- |
| `account_number` | current, savings, credit, other | 4 to 34 letters or digits (credit: 4 to 20) |
| `sort_code` (UK) | current, savings | 6 digits |
| `ifsc` (India) | current, savings | 11 characters, such as `HDFC0001234` |
| `routing_number` (US) | current, savings | 9 digits |
| `card_ending` | credit | the last 4 or 5 digits only |
| `email` | wallet | an email address |

```python
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        accounts = session.accounts
        bills = next(a for a in accounts.list() if a.name == "Everyday")

        bills = accounts.update(bills.id, sort_code="04-00-04", account_number="12345678")
        print(bills.sort_code, bills.account_number)  # 040004 12345678
        accounts.update(bills.id, sort_code=None)  # None clears a number
```

- **Never a full card number:** give only `card_ending`. A full one is refused.
- **Private:** the numbers are stored in the encrypted family database, left out when an account is
  printed, never repeated in error messages, and cleared when the account is deleted. Show them
  masked in your own screens.
- **Format only:** a number that passes the check is not proof the account exists.

## Check while typing

`identifier_rules()` returns the rules behind these formats, so your own screen can check a number
before saving it:

```python
from penzo.accounts import identifier_rules

rules = identifier_rules()
print(sorted(rules))  # ['countries', 'identifiers', 'types']
```

`identifiers` has the rule for each number, `countries` the account number rule of each country for
current and savings accounts, and `types` the tighter rules of some account types. It is a copy, and
`accounts.create` still checks every number.

Next: [Limits and errors](limits.md)
