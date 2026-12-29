// An account can hold several currencies: its main one and, with Pro, others.

/** Every currency the account holds, the main one first. */
export const currenciesOf = (account) => [
  account.currency,
  ...(account.other_currencies ?? []).map((each) => each.currency),
];

/** One entry for each account and currency, each with that currency's balance. */
export const perCurrency = (accounts) =>
  accounts.flatMap((account) => [
    account,
    ...(account.other_currencies ?? []).map((held) => ({ ...account, ...held })),
  ]);

/** What `accounts` hold, to be shown in another currency. Unknown balances are left out. */
export const balanceItems = (accounts) =>
  perCurrency(accounts).map((each) => ({
    id: `${each.id}:${each.currency}`,
    amount_minor: each.balance_minor ?? each.net_minor ?? null,
    currency: each.currency,
    // What transactions add up to is converted, but is not a balance to total.
    counted: each.balance_minor !== null,
  }));
