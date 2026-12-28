import { bankIcon, bankName } from '../banks.js';

const TOP = 5;
const ICONS = new Map([
  ['account', 'wallet2'],
  ['merchant', 'shop'],
]);

// A row's name and icon: banks are named as the total balance names them.
const described = (row, show) =>
  show === 'institution'
    ? { label: bankName(row.key), icon: bankIcon(row.key) }
    : { label: row.label || 'No merchant', icon: ICONS.get(show) };

// What a row is ranked by: the direction on show, or both together.
const weight = (row, view) =>
  (view === 'out' ? 0 : row.money_in_minor) + (view === 'in' ? 0 : row.money_out_minor);

/**
 * Each currency's money in and out, with its five largest rows; currencies are never added.
 * The rows of a breakdown add up to the totals.
 */
export function summarise(found, { show, view, currency }) {
  const currencies = [...new Set(found.map((row) => row.currency))];
  const shown = currencies.includes(currency) ? [currency] : currencies;
  const groups = shown.map((code) => {
    const rows = found.filter((row) => row.currency === code);
    const sum = (name) => rows.reduce((total, row) => total + row[name], 0);
    return {
      currency: code,
      moneyIn: sum('money_in_minor'),
      moneyOut: sum('money_out_minor'),
      months: show === 'trend' ? rows : [],
      rows: ['total', 'trend'].includes(show)
        ? []
        : rows
            .filter((row) => weight(row, view) > 0)
            .sort((a, b) => weight(b, view) - weight(a, view))
            .slice(0, TOP)
            .map((row) => ({ ...row, ...described(row, show) })),
    };
  });
  return { currencies, groups };
}
