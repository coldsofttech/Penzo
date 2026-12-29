# Reports

## Reports

Each takes `date_from`, `date_to` and, for the family admin, `everyone=True`. Amounts are in minor
units, and currencies are never added together.

```python
session.transactions.money()  # money in and out for each currency
session.transactions.money(by="account")  # or "institution"; "month" and "category" need Pro
session.transactions.spending()  # money out by top-level category, largest first
session.transactions.transfers(limit=10)  # latest transfers and the period's totals
session.transactions.daily_totals()  # money in and out by day
```

| Method | Returns |
| --- | --- |
| `money` | `MoneyFlow`: `currency`, `key`, `label`, `money_in_minor`, `money_out_minor`. Both amounts are positive. |
| `spending` | `CategorySpending`: `currency`, `category_id`, `category_name`, `spent_minor`. Pass `category_id` or `merchant` to narrow it; `merchant=""` is the money naming none. |
| `merchant_spending` | `MerchantSpending`: `currency`, `merchant` (empty when none is named), `spent_minor`. |
| `daily_totals` | `DailyTotals`: `date`, `currency`, `money_in_minor`, `money_out_minor` (negative). Takes a `TransactionFilter`. |
| `transfers` | `TransferSummary`: `items`, `totals` and `routes`. |

In a `TransferSummary`, each of `items` is a `Transfer` (`id`, `date`, the `from_account_*` and
`to_account_*` IDs and names, `amount_minor`, `currency`), and each of `totals` a `TransferTotal`
(`currency`, `amount_minor`). With Pro, `by_route=True` fills `routes` with a `TransferRoute` for
each pair of accounts, with its `amount_minor` and `count`.
