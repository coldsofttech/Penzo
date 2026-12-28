# Merchants

A merchant is who money was paid to. Each one belongs to a category, which is used for any
description that names it (see [rules](rules.md#how-a-category-is-chosen)). `session.merchants` (`Merchants`) holds the merchants Penzo ships and
those your family added.

```python
import penzo
from penzo.merchants import MerchantRegion, MerchantType

with penzo.client() as client, client.family.login("Smith", "green-lantern-evening") as session:
    groceries = next(c for c in session.categories.list() if c.name == "Groceries")
    farm = session.merchants.create(
        "Hill Farm", groceries.id, type=MerchantType.SHOP, region=MerchantRegion.UK
    )
    session.merchants.update(farm.id, name="Hill Farm Shop", region=None)
    for merchant in session.merchants.list():
        print(merchant.name, merchant.type, merchant.system)
    session.merchants.delete(farm.id)
```

## Methods

| Method | What it does |
| --- | --- |
| `list()` | Every merchant the signed-in profile can use, in name order, as `MerchantInfo`. |
| `create(name, category_id, *, type=None, region=None)` | Adds a merchant of your own. |
| `update(merchant_id, *, name, category_id, type, region)` | Changes what you pass. `None` clears `type` or `region`. |
| `delete(merchant_id)` | Removes a merchant of your own. |
| `types()` | Every type, as `MerchantTypeInfo`. |
| `custom_limit()` | How many merchants of your own the plan allows. `None` is no limit. |
| `keywords_allowed()` | Whether the plan lets you add your own keywords. |

The admin also has `pending()`, `approve`, `merge` and `dismiss` for what other profiles add. See
[who can change what](categories.md#who-can-change-what). Errors are the
[category errors](categories.md#errors).

## What a merchant holds

`MerchantInfo` has these fields.

| Field | What it is |
| --- | --- |
| `id`, `name` | The merchant's ID and name. |
| `category_id` | The category it belongs to. |
| `shared` | `False` while another profile's merchant waits for the admin. |
| `type` | A `MerchantType`, the key of a type an add-on added, or `None`. |
| `system` | `True` for a merchant Penzo ships. |
| `region` | A `MerchantRegion`, or `None`. |

## Shipped merchants

`list()` includes the merchants Penzo ships. The admin may change only their category, and nobody
can remove them. They don't count towards your limit.

`Merchant` has a member for each free one, such as `Merchant.TESCO`. Its value is the merchant's
name, and it has a `type`, a `region` and a default `category`, written as
`<category key>.<subcategory key>`.

```python
from penzo.merchants import Merchant

print(Merchant.TESCO.value, Merchant.TESCO.type, Merchant.TESCO.region, Merchant.TESCO.category)
```

Penzo Pro adds more merchants (`ProMerchant`).

## Keywords

`keywords` are the words shipped with a merchant; they can't be changed. `added_keywords` are your
own, which Pro can set on any merchant, shipped ones included:

```python
family.merchants.update(merchant.id, added_keywords=["tesco metro"])
```

The list replaces your earlier one. Each keyword has 2 to 60 characters, up to 20 a merchant, and
matches whole words in a description, ignoring case. `family.merchants.keywords_allowed()` says
whether the plan lets you add them. Without Pro, those already added keep working and can be removed.

## Types and regions

`MerchantType` is `SHOP`, `UTILITY`, `TRANSPORT`, `PERSON`, `COMPANY` or `OTHER`. Penzo Pro adds
more, such as `ProMerchantType.GOVERNMENT`.

`types()` returns each type's `key`, `name`, `icon` (a Bootstrap icon name) and `available`.
`available` is `False` for a type that needs a license, and `create` and `update` refuse it. A
merchant that already has such a type keeps it.

`MerchantRegion` is `UK`, `INDIA`, `US` or `GLOBAL`.

## Free and Pro

The free plan allows 5 merchants of your own per family. `create` raises `CategoryLimitError`
beyond that. Pro has no limit.
