import { BALANCE_DEFAULTS, SIZES, SPENDING_DEFAULTS } from './sizes.js';

/** Every home page widget, in the order a new profile sees them. `height` is a guess until drawn. */
export const WIDGETS = [
  { id: 'balance', title: 'Total balance', icon: 'wallet2', height: 300 },
  { id: 'money_in', title: 'Money in', icon: 'arrow-down-left-circle', columns: 1, height: 100 },
  { id: 'money_out', title: 'Money out', icon: 'arrow-up-right-circle', columns: 1, height: 100 },
  { id: 'recent', title: 'Recent activity', icon: 'receipt', columns: 2, height: 300 },
  { id: 'spending', title: 'Spending by category', icon: 'pie-chart', height: 460 },
];

const DEFAULTS = new Map([
  ['balance', BALANCE_DEFAULTS],
  ['spending', SPENDING_DEFAULTS],
]);

export const settingsFor = (saved, id) => ({
  ...(DEFAULTS.get(id) ?? { hidden: false }),
  ...saved[id],
});

/** All widgets in the saved order; any it does not name come last. */
export function ordered(saved) {
  const names = saved.order ?? [];
  const rank = ({ id }) => (names.includes(id) ? names.indexOf(id) : names.length);
  return [...WIDGETS].sort((a, b) => rank(a) - rank(b));
}

export const columnsOf = (widget, saved) =>
  widget.columns ?? SIZES.find((size) => size.value === settingsFor(saved, widget.id).size).columns;
