# Refunds

## Refunds (Pro)

```python
payments = session.transactions.refund_candidates(money_id)
# before the money is added:
session.transactions.refund_candidates_for(account_id, 3000, date(2025, 12, 4))
session.transactions.link_refund(money_id, payments[0].id)
session.transactions.refunds_of(payments[0].id)  # works on any plan
session.transactions.unlink_refund(money_id)  # works on any plan
```

A refund takes its payment's category and follows it. It is not money in: it reduces money out on
its own date. The refunds of a payment cannot add up to more than it. `refund_of_id` names the
payment, and the payment's `refunded_minor` how much has come back.

`can_link_refunds()` says whether the plan links refunds. The candidate methods return up to 50
payments, newest first, and take `search`.
