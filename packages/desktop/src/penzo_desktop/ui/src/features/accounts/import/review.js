// What the review screen works out from the rows: totals, balances and filters.
import { toMinor, toText } from './rows.js';

export const FILTERS = [
  ['all', 'All'],
  ['duplicates', 'Already saved'],
  ['problems', 'Problems'],
];

// Problems are those found on reading, so a row stays listed while it is being corrected.
export const matches = (row, filter) =>
  filter === 'all' || Boolean(filter === 'duplicates' ? row.duplicate : row.problem);

/** Digits split from the right: `last` of them, then `others` at a time. */
function groupDigits(digits, last, others) {
  if (digits.length <= last) return [digits];
  return [...groupDigits(digits.slice(0, -last), others, others), digits.slice(-last)];
}

/** The amount with the currency's symbol and separators, as the server describes them. */
export function formatMoney(minor, currency) {
  if (minor === null) return '–';
  const { symbol, exponent, decimal_separator: mark, thousands_separator: group } = currency;
  const [last, others] = currency.digit_groups ?? [3, 3];
  const [whole, fraction] = toText(Math.abs(minor), exponent).split('.');
  const grouped = groupDigits(whole, last, others).join(group);
  // A symbol ending in a letter or full stop would run into the digits.
  const gap = /[\p{L}.]$/u.test(symbol) ? ' ' : '';
  const amount = fraction ? `${grouped}${mark}${fraction}` : grouped;
  return `${minor < 0 ? '-' : ''}${symbol}${gap}${amount}`;
}

/** Money in and out across the ticked rows, in minor units. */
export function totals(rows, exponent) {
  const result = { count: 0, moneyIn: 0, moneyOut: 0, duplicates: 0 };
  for (const row of rows) {
    if (row.duplicate) result.duplicates += 1;
    if (!row.include) continue;
    result.count += 1;
    const minor = toMinor(row.amount, exponent) ?? 0;
    result[minor < 0 ? 'moneyOut' : 'moneyIn'] += minor;
  }
  return result;
}

/**
 * Opening and closing balance of the file as read, or nulls when it has none. Files run oldest
 * or newest first: the order whose running balance adds up is used, then the dates.
 */
export function statementBalances(rows, invert = false) {
  const sign = invert ? -1 : 1;
  const ordered = [...rows].sort((a, b) => a.line - b.line);
  const reversed = [...ordered].reverse();
  const known = (value) => value !== null && value !== undefined;
  const addsUp = (list) =>
    list.filter(
      (row, i) =>
        i > 0 &&
        known(row.balance_minor) &&
        list[i - 1].balance_minor + sign * row.amount_minor === row.balance_minor,
    ).length;
  const difference = addsUp(reversed) - addsUp(ordered);
  const newestFirst = difference > 0 || (difference === 0 && ordered[0]?.date > reversed[0]?.date);
  const list = newestFirst ? reversed : ordered;
  const first = list[0];
  const last = list.at(-1);
  return {
    opening:
      known(first?.balance_minor) && known(first.amount_minor)
        ? first.balance_minor - sign * first.amount_minor
        : null,
    closing: last?.balance_minor ?? null,
  };
}
