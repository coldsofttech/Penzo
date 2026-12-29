import { perCurrency } from '../../../shared/currencies.js';
import { bankKey, bankName } from '../banks.js';

const byName = (a, b) => a.name.localeCompare(b.name);
// Accounts with no balance go last.
const balanceOf = (account) => account.balance_minor ?? -Infinity;
const byBalance = (a, b) => balanceOf(b) - balanceOf(a) || byName(a, b);

/** Open accounts that the settings leave in, in the order chosen. */
export const listed = (accounts, { excluded, sort }) =>
  accounts
    .filter((each) => !each.closed_at && !excluded.includes(each.id))
    .sort(sort === 'name' ? byName : byBalance);

/** What `accounts` hold, one subtotal for each currency; unknown balances are left out. */
function subtotals(accounts) {
  const totals = new Map();
  for (const { currency, balance_minor: minor } of perCurrency(accounts)) {
    if (minor !== null) totals.set(currency, (totals.get(currency) ?? 0) + minor);
  }
  return [...totals].sort(([a], [b]) => a.localeCompare(b));
}

/** The accounts under their bank or company, by its name. */
export const byBank = (accounts) =>
  [...new Set(accounts.map(bankKey))]
    .map((key) => {
      const held = accounts.filter((each) => bankKey(each) === key);
      return { key, name: bankName(key), accounts: held, totals: subtotals(held) };
    })
    .sort(byName);
