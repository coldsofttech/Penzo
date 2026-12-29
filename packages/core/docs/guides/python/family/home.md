# Home page figures and settings

These help an application show where a family stands. `session` is a signed-in
[family](README.md).

## First steps

```python
started = session.getting_started()  # a GettingStarted
if not started.finished:
    for step in started.steps:  # each a StartStep
        print(step.key, step.done)
```

The keys are `profiles` (admin only), `account`, `transaction` and `review`, which is done once you
correct a merchant or category. Once all are done, `finished` stays `True` and there are no steps.

## Plan usage

```python
for usage in session.plan_usage():  # each a PlanUsage
    print(usage.key, usage.used, usage.limit)  # a limit of None means no limit
```

The keys are `families`, `adults`, `juniors`, `current`, `savings`, `credit`, `institutions`,
`merchants`, `categories` and `subcategories`. For subcategories, `used` is the most in any one
category.

## Transfers between profiles

`session.family_transfers()` says whether money can be transferred between profiles. It is off until
the admin calls `session.set_family_transfers(True)`. See
[Transfers](../transactions/transfers.md).

## Total cards (Pro)

`session.total_currencies()` returns a `TotalCurrencies`. See
[Find transactions](../transactions/filtering.md).

`GettingStarted`, `StartStep`, `PlanUsage` and `TotalCurrencies` are imported from `penzo.families`.
