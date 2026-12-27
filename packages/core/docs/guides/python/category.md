# Categories, merchants and rules

A signed-in session gives three lists. The examples after the first one go inside its `with` block.

```python
import penzo

with penzo.client() as client, client.family.login("Smith", "green-lantern-evening") as session:
    groceries = next(c for c in session.categories.list() if c.name == "Groceries")
    markets = session.categories.create("Farm shops", parent_id=groceries.id)
    session.merchants.create("Hill Farm", markets.id)
    session.category_rules.create(markets.id, text="farm gate", max_amount="50")

    chosen = session.category_rules.categorise("CARD PAYMENT TO HILL FARM 1234", amount=-12)
    print(chosen.merchant, chosen.reason)
```

## Categories

`session.categories` lists, adds, renames and removes categories. Each is a `CategoryInfo` with `id`,
`name`, `type`, `parent_id` (set for a subcategory), `system`, `custom`, `shared` and `icon`.

```python
from penzo.categories import CategoryType

pets = session.categories.create("Pets", type=CategoryType.SPEND, icon="heart")
session.categories.rename(pets.id, "Animals")
session.categories.delete(pets.id)  # also removes its subcategories and rules
```

The types are `income`, `spend`, `neutral` (not counted as spend) and `excluded` (left out of
totals). A subcategory takes its parent's type.

## Merchants and rules

`session.merchants` links a name to a category, with `list`, `create`, `update` and `delete`, and
returns `MerchantInfo`. `session.category_rules` (`CategoryRules`) has `list`, `create`, `update`, `delete` and
`categorise`, and returns `RuleInfo`. A rule needs a merchant or some text, and can also set
`min_amount`, `max_amount` and `account_id`.

`categorise(description, amount=None, account_id=None)` returns a `Categorisation` with
`merchant`, `category_id` and `reason`.

## Free and Pro

The free plan includes Income, Housing, Utilities, Groceries and Transport, plus Transfers, Cash and
Other. You can add 5 categories of your own, and any category holds up to 5 subcategories. Pro adds more
categories and merchants and has no limit. Anything already in use keeps working.

`session.categories.custom_limit()` and `session.categories.subcategory_limit()` return the limits.
`None` means there is no limit.

## Icons

Every category has an icon from `penzo.icons`, which lists the free Bootstrap icons with words to
find them by. Pass `icon` when you add or rename a category. `list_icons()` returns them all as `IconInfo`, and `is_icon(name)`
says whether a name is one of them.

```python
from penzo.icons import Icon, search_icons

names = [icon.name for icon in search_icons("shopping")]
session.categories.create("Markets", icon=Icon.BASKET)
```

`Icon` has a member for each free icon, and its value, such as `"basket"`, works too. With the Pro
categories add-on, `from penzo_addon_categories import ProIcon` gives the Pro ones, such as
`ProIcon.TSUNAMI`.

The free plan can choose 40 icons and 10 of the 20 profile avatars; the Pro categories add-on adds the rest of the icons.
`session.categories.icons()` lists every icon installed, and
`session.categories.locked_icons()` and `client.family.locked_avatars()` say what is left out.
Anything already chosen stays.

## How a category is chosen

1. The profile's own rules, then the family's, newest first. Every condition of a rule must match.
2. Merchants the family added.
3. The merchants shipped with Penzo (UK and India).
4. Otherwise, Uncategorised.

`reason` says which of these applied.

## Who can change what

- What the admin adds is for the whole family.
- What another profile adds is its own until the admin decides. `shared` is `False` meanwhile.
- On each of the three lists, the admin's `pending()` returns what waits, as `PendingItem`s with
  `id`, `name`, `added_by` and `added_at`. The admin then approves it (`approve`), replaces it with a
  shared one (`merge`, not for rules) or leaves it with that profile (`dismiss`).
- Only the admin can rename or remove something the family shares.
- `Cash`, `Cash withdrawals`, `Transfers`, `Between my accounts`, `Card payments`, `Other` and
  `Uncategorised` cannot be renamed or removed. You can still add subcategories of your own under them.

## Errors

All are in `penzo.categories`, and are raised for merchants and rules too.

| Error | When |
| --- | --- |
| `CategoryError` | A detail or a change is not allowed. |
| `CategoryNotFoundError` | The signed-in profile has no such item. |
| `DuplicateCategoryError` | The name is already in use. |
| `CategoryLimitError` | The plan allows no more, or the choice needs Pro. |
