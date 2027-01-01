# Rules

A rule puts a transaction in a category, by its merchant or by words in its description.
`session.category_rules` (`CategoryRules`) holds them and works out the category of a description.

```python
from decimal import Decimal

import penzo

with penzo.client() as client, client.families.login("Smith", "green-lantern-evening") as session:
    groceries = next(c for c in session.categories.list() if c.name == "Groceries")
    rule = session.category_rules.create(groceries.id, text="farm gate", max_amount="50")

    chosen = session.category_rules.categorise(
        "CARD PAYMENT TO FARM GATE 1234", amount=Decimal("-12")
    )
    print(chosen.category_id == groceries.id, chosen.reason)

    session.category_rules.delete(rule.id)
```

## Methods

`CategoryRules` has `list`, `create`, `update`, `delete` and `categorise`, and returns `RuleInfo`.
A rule needs a merchant or some text, and can also set `min_amount`, `max_amount` and `account_id`.

`categorise(description, amount=None, account_id=None)` returns a `Categorisation` with
`merchant`, `category_id`, `reason` and `merchant_type` (`None` when not known).

## How a category is chosen

The first of these that applies wins:

1. The profile's own rules, then the family's, newest first. Every condition of a rule must match.
2. An earlier choice of yours for the same name, when an add-on remembers them.
3. A merchant the family added.
4. Penzo's rules for words that settle it, such as a tax refund or interest paid in.
5. The merchants shipped with Penzo, and those Pro adds.
6. Penzo's other rules for common words.
7. Otherwise, **Uncategorised** for money out and **Other income** for money in.

`reason` says which of these applied.

## With licensed add-ons

A [licensed](licensing.md) add-on can also:

- supply its own rules for common words, which work alongside Penzo's;
- remember the category you give a transaction, and use it for later ones of the same name, in the
  same direction. Choosing Uncategorised forgets it;
- file payments that repeat under **Other subscriptions**: money out, with the same name and amount,
  at least three times about a month apart. Only newly added transactions that nothing else placed
  are filed.

## Who can change what

Rules follow the same [approval flow](categories.md#who-can-change-what) as categories, except that a
pending rule cannot be merged. Errors are the [category errors](categories.md#errors).
