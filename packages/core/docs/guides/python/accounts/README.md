# Accounts

An **account** is somewhere money is kept: a bank account, a card, cash and so on. Each belongs to
one [profile](../profiles/README.md), and `session.accounts` works only with the accounts of the profile that
is signed in.

## Pages

These examples follow on from the [profile guide](../profiles/README.md), so read the pages in this order.

| Page | What it covers |
| --- | --- |
| [Add accounts](adding.md) | Adding one, account classes and institutions |
| [Account numbers](numbers.md) | Numbers that match a statement to its account |
| [Limits and errors](limits.md) | What Free allows, and what is raised |
| [Manage accounts](managing.md) | Changing, closing and deleting |
| [Accounts and profiles](profiles.md) | Privacy, and removing a profile |
| [Balances](balances.md) | Balance over time, other currencies and transfer targets |

## Account types

`AccountType`, imported from `penzo.accounts`, lists the kinds of account. Pass a
member or its value. Anything else raises `AccountError`.

| Member | Value | Use it for |
| --- | --- | --- |
| `AccountType.CURRENT` | `"current"` | Everyday banking |
| `AccountType.SAVINGS` | `"savings"` | Money set aside |
| `AccountType.CREDIT` | `"credit"` | A credit card or finance |
| `AccountType.CASH` | `"cash"` | Notes and coins |
| `AccountType.WALLET` | `"wallet"` | A digital wallet, such as PayPal or Wise |
| `AccountType.OTHER` | `"other"` | Anything else |

`list(AccountType)` gives them all. An account's `type` is one of these, and it can be changed with
`accounts.update(account_id, account_type=AccountType.SAVINGS)` if the new type has a free slot.

A digital wallet is for a balance held with an institution such as PayPal, Wise, Skrill or Paytm. Money
you owe, such as pay-later, is a credit account, and a full bank account is current or savings.

Next: [Add accounts](adding.md)
