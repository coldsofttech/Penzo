# Categories, merchants and rules

A logged in family gives three lists.

```python
with client.family.login("Smith", "password123456") as family:
    groceries = next(c for c in family.categories.list() if c.name == "Groceries")
    markets = family.categories.create("Farm shops", parent_id=groceries.id)
    family.merchants.create("Hill Farm", markets.id)
    family.category_rules.create(markets.id, text="farm gate", max_amount="50")

    chosen = family.category_rules.categorise("CARD PAYMENT TO HILL FARM 1234", amount=-12)
    print(chosen.merchant, chosen.reason)
```

## How a category is chosen

1. The profile's own rules, then the family's, newest first. Every condition of a rule must match.
2. Merchants the family added.
3. The merchants shipped with Penzo (UK and India).
4. Otherwise, Uncategorised.

`reason` says which of these applied.

## Who can change what

- What the admin adds is for the whole family.
- What another profile adds is its own until the admin approves it (`approve`), replaces it with a
  shared one (`merge`, not for rules) or leaves it with that profile (`dismiss`).
- Only the admin can rename or remove something the family shares.
- `Transfers`, `Other` and `Uncategorised` can be renamed but not removed.
