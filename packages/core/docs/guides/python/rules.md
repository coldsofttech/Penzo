# Rules

A rule puts a transaction in a category, by its merchant or by words in its description.
`session.category_rules` (`CategoryRules`) holds them and works out the category of a description.

```python
import penzo

with penzo.client() as client, client.family.login("Smith", "green-lantern-evening") as session:
    groceries = next(c for c in session.categories.list() if c.name == "Groceries")
    rule = session.category_rules.create(groceries.id, text="farm gate", max_amount="50")

    chosen = session.category_rules.categorise("CARD PAYMENT TO FARM GATE 1234", amount=-12)
    print(chosen.category_id == groceries.id, chosen.reason)

    session.category_rules.delete(rule.id)
```

## Methods

`CategoryRules` has `list`, `create`, `update`, `delete` and `categorise`, and returns `RuleInfo`.
A rule needs a merchant or some text, and can also set `min_amount`, `max_amount` and `account_id`.

`categorise(description, amount=None, account_id=None)` returns a `Categorisation` with
`merchant`, `category_id`, `reason` and `merchant_type` (`None` when not known).

## How a category is chosen

1. The profile's own rules, then the family's, newest first. Every condition of a rule must match.
2. Merchants the family added.
3. The merchants shipped with Penzo, and those Pro adds.
4. Otherwise, Uncategorised.

`reason` says which of these applied.

## Who can change what

Rules follow the same [approval flow](categories.md#who-can-change-what) as categories, except that a
pending rule cannot be merged. Errors are the [category errors](categories.md#errors).
