# Balances and transfer targets

## Balance over time (Pro)

```python
for trend in session.accounts.balance_trend(date_from=date(2026, 1, 1)):
    print(trend.account_id, trend.currency)
    for point in trend.points:  # oldest first
        print(point.date, point.balance_minor)
```

It returns a `BalanceTrend` for open accounts, each with `BalancePoint`s for the end of a day. It
takes `date_from`, `date_to` and, for the admin, `everyone=True`. Without Pro it raises
`AccountLimitError`.

## Other currencies

With Pro, an account can hold currencies besides its main one. `account.other_currencies` lists a
`CurrencyBalance` for each: `currency`, `opening_balance_minor`, `opening_date`, `balance_minor`,
`balance_date`, `net_minor` and `net_date`. See
[several currencies](../transactions/transfers.md).

## Another profile's accounts

`session.accounts.transfer_targets()` returns a `TransferTarget` (`id`, `name`, `type`, `currency`,
`owner_name`) for each account of another profile you can send money to, without its balance. It is
empty unless the admin allows [transfers between profiles](../family/home.md).

All are imported from `penzo.accounts`.
