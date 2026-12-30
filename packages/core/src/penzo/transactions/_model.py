"""What listing transactions takes and returns."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date
    from datetime import date as _Day
    from decimal import Decimal

__all__ = ["CurrencyTotals", "DailyTotals", "Transaction", "TransactionFilter", "TransactionPage"]


@dataclass(frozen=True)
class NewTransaction:
    """A transaction to add with ``Transactions.add_many``.

    Money out is negative, money in is positive. A category and merchant left out are filled in
    from the description.
    """

    date: date
    amount_minor: int
    description: str | None = None
    merchant: str | None = None
    category_id: str | None = None
    note: str | None = None
    currency: str | None = None


@dataclass(frozen=True)
class Transaction:
    """A money movement. Money out is negative, money in is positive.

    ``imported`` means its date and amount are locked. ``original_description``
    is the statement's wording, set only while ``description`` overrides it. ``editable`` says
    whether the signed-in profile can change it. The values are left out when it is printed.

    ``transfer_id`` is shared by the two sides of a transfer between accounts. The other
    ``transfer_`` fields describe the other side, when its account can be listed.
    ``transfer_other_kept`` means deleting this one only unlinks the other side, which was
    imported or is in an account that isn't yours.
    ``transfer_received`` means another profile sent it, so only its note and category change.
    Between currencies, ``transfer_fee_minor`` is the fee, part of the amount sent, and
    ``transfer_rate`` is what one unit sent bought after it. The fee also has its own entry,
    which counts towards nothing: the sending side names it in ``fee_id``, and the entry names
    the sending side in ``fee_of_id``.
    ``has_statement`` means its statement file can be opened.

    ``refund_of_`` fields name the payment a linked refund returns. ``refunded_minor`` is how
    much of a payment has come back.
    """

    id: str
    account_id: str
    account_name: str = field(repr=False)
    date: date
    description: str = field(repr=False)
    original_description: str | None = field(repr=False)
    amount_minor: int = field(repr=False)
    currency: str
    merchant: str | None = field(repr=False)
    category_id: str
    category_name: str
    note: str | None = field(repr=False)
    imported: bool
    editable: bool
    transfer_id: str | None = None
    transfer_account_id: str | None = None
    transfer_account_name: str | None = field(default=None, repr=False)
    transfer_amount_minor: int | None = field(default=None, repr=False)
    transfer_currency: str | None = None
    transfer_other_kept: bool = False
    transfer_received: bool = False
    transfer_fee_minor: int | None = field(default=None, repr=False)
    transfer_rate: Decimal | None = field(default=None, repr=False)
    fee_id: str | None = None
    fee_of_id: str | None = None
    has_statement: bool = False
    refund_of_id: str | None = None
    refund_of_name: str | None = field(default=None, repr=False)
    refund_of_date: _Day | None = None
    refunded_minor: int = field(default=0, repr=False)
    # Why it has its category, and whether a rule asked for it to be checked.
    reason: str | None = field(default=None, repr=False)
    needs_review: bool = False


@dataclass(frozen=True)
class TransactionFilter:
    """Which transactions to list. A field left as None does not filter.

    Args:
        search: Words that must all match, each in any of the description, merchant, note,
            category, subcategory, currency, account name, bank, account type, profile
            name, merchant type, amount or date.
        date_from: The first day to include.
        date_to: The last day to include.
        account_id: One account.
        category_id: A category, with its subcategories.
        merchant: A merchant's whole name, in any case.
        min_amount: The smallest size, money in or out, in each transaction's own currency.
        max_amount: The largest size.
        direction: ``"in"`` for income or ``"out"`` for spending. Like the totals, this leaves
            out transfers between your own accounts.
        uncategorised: Only transactions that still have no category.
        no_merchant: Only transactions with no merchant, or ``Other``.
    """

    search: str | None = None
    date_from: date | None = None
    date_to: date | None = None
    account_id: str | None = None
    category_id: str | None = None
    merchant: str | None = None
    min_amount: Decimal | str | None = None
    max_amount: Decimal | str | None = None
    direction: str | None = None
    uncategorised: bool = False
    no_merchant: bool = False


@dataclass(frozen=True)
class CurrencyTotals:
    """The totals of the filtered transactions in one currency. Currencies are never added.

    Transfers between your own accounts and their fee entries are counted, but are not money
    in or out. A linked refund is not money in: it reduces money out.
    """

    currency: str
    money_in_minor: int
    money_out_minor: int
    count: int

    @property
    def net_minor(self) -> int:
        """Money in plus money out, which is negative."""
        return self.money_in_minor + self.money_out_minor


@dataclass(frozen=True)
class DailyTotals:
    """Money in and out on one day in one currency. Money out is negative."""

    date: date
    currency: str
    money_in_minor: int
    money_out_minor: int


@dataclass(frozen=True)
class CategorySpending:
    """Money out in one top-level category and currency, as a positive amount."""

    currency: str
    category_id: str
    category_name: str
    spent_minor: int


@dataclass(frozen=True)
class MerchantSpending:
    """Money out at one merchant in one currency. ``merchant`` is empty when none is named."""

    currency: str
    merchant: str
    spent_minor: int


@dataclass(frozen=True)
class MoneyFlow:
    """Money in and out in one currency, both as positive amounts.

    ``key`` and ``label`` name the month, account, bank, category or merchant;
    both are empty for a total. By bank, cash held with none is labelled ``Cash`` and has
    its own key; other accounts with none have both empty.
    """

    currency: str
    key: str
    label: str
    money_in_minor: int
    money_out_minor: int


@dataclass(frozen=True)
class TransactionPage:
    """One page of the filtered transactions, with the count and totals of all of them."""

    items: tuple[Transaction, ...]
    total_count: int
    totals: tuple[CurrencyTotals, ...]
    page: int
    page_size: int
