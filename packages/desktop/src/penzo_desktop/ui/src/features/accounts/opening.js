import { exponentOf, formatAmount, toMinor, toText } from '../../shared/money.js';

// What a card owes is money out of the account, so it is typed positive and held negative.
const signOf = (type) => (type === 'credit' ? -1 : 1);

export const openingLabel = (type) => (type === 'credit' ? 'Amount owed' : 'Opening balance');

export function openingText(account) {
  const minor = account?.opening_balance_minor ?? null;
  if (minor === null) return '';
  return toText(minor * signOf(account.type), exponentOf(account.currency));
}

/** The two fields to send. Blank sends nothing, or clears what `account` had. */
export function openingChanges(amount, date, type, currency, account) {
  if (!amount.trim() && !date) {
    return account?.opening_date ? { opening_balance_minor: null, opening_date: null } : {};
  }
  const minor = toMinor(amount, exponentOf(currency));
  if (minor === null || !date) {
    throw new Error(`Give both the ${openingLabel(type).toLowerCase()} and its date, or neither.`);
  }
  return { opening_balance_minor: minor * signOf(type) || 0, opening_date: date };
}

/** How a balance reads: the word says which way the money is, so the amount has no sign. */
export function balanceParts(minor, type, currency) {
  let label = minor < 0 ? 'Overdrawn' : 'Balance';
  if (type === 'credit') label = minor > 0 ? 'In credit' : 'Owed';
  return { label, amount: formatAmount(Math.abs(minor), currency) };
}

/**
 * The money figure shown for an account: its balance, or else what its transactions add up to.
 * Null when there is neither.
 */
export function accountFigure(balance, net, type, currency) {
  if (balance !== null && balance !== undefined) {
    return { minor: balance, ...balanceParts(balance, type, currency) };
  }
  if (net === null || net === undefined) return null;
  return {
    net: true,
    minor: net,
    label: 'Net of transactions',
    amount: formatAmount(net, currency),
  };
}

/** The balance to preview: the saved one until the opening is changed, then what is typed. */
export function preview(account, amount, date, type, currency) {
  if (account && amount === openingText(account) && date === (account.opening_date ?? '')) {
    const { balance_minor, balance_date, net_minor, net_date } = account;
    const net = net_minor ?? null;
    // Named `net`, as the summary expects it.
    return { balance_minor, balance_date, ...(net === null ? {} : { net, net_date }) };
  }
  const minor = toMinor(amount, exponentOf(currency));
  if (minor === null || !date) return {};
  return { balance_minor: minor * signOf(type) || 0, balance_date: date };
}
