import {
  ACCOUNTS_DEFAULTS,
  BALANCE_DEFAULTS,
  CHART_DEFAULTS,
  CURRENCY_DEFAULTS,
  MONEY_DEFAULTS,
  NOTIFICATION_DEFAULTS,
  RECENT_DEFAULTS,
  REVIEW_DEFAULTS,
  SIZE_DEFAULTS,
  SIZES,
  SPENDING_DEFAULTS,
  TRANSFERS_DEFAULTS,
} from './sizes.js';

const MONEY = { type: 'money', icon: 'arrow-down-up', height: 200 };
const MONEY_TITLES = new Map([
  ['in', 'Money in'],
  ['out', 'Money out'],
  ['both', 'Money in / out'],
]);

/**
 * Every widget that can be on the page, in the order a new profile sees them. Those of one
 * `type` are copies of it. `height` is a guess until drawn.
 */
export const WIDGETS = [
  { id: 'balance', type: 'balance', title: 'Total balance', icon: 'wallet2', height: 300 },
  { id: 'money', ...MONEY },
  {
    id: 'spending',
    type: 'spending',
    title: 'Spending by category',
    icon: 'pie-chart',
    height: 460,
  },
  { id: 'money_2', ...MONEY },
  { id: 'summary', type: 'summary', title: 'Summary', icon: 'clipboard-data', height: 360 },
  { id: 'chart', type: 'chart', title: 'Spending chart', icon: 'bar-chart', height: 360 },
  { id: 'recent', type: 'recent', title: 'Recent transactions', icon: 'receipt', height: 300 },
  { id: 'notifications', type: 'notifications', title: 'Notifications', icon: 'bell', height: 300 },
  { id: 'missing', type: 'missing', title: 'Missing items', icon: 'calendar-x', height: 300 },
  {
    id: 'regular_upcoming',
    type: 'regular_upcoming',
    title: 'Upcoming payments',
    icon: 'calendar-event',
    height: 300,
  },
  {
    id: 'regular_changes',
    type: 'regular_changes',
    title: 'Amount changes',
    icon: 'graph-up-arrow',
    height: 300,
  },
  { id: 'usage', type: 'usage', title: 'Plan usage', icon: 'speedometer2', height: 500 },
  { id: 'accounts', type: 'accounts', title: 'Account balances', icon: 'bank', height: 300 },
  { id: 'transfers', type: 'transfers', title: 'Transfers', icon: 'arrow-left-right', height: 300 },
  { id: 'review', type: 'review', title: 'Transfers to review', icon: 'shuffle', height: 200 },
  {
    id: 'currency',
    type: 'currency',
    title: 'Currency overview',
    icon: 'currency-exchange',
    height: 240,
  },
  { id: 'net_worth', type: 'net_worth', title: 'Net worth', icon: 'graph-up-arrow', height: 360 },
];

const DEFAULTS = new Map([
  ['balance', BALANCE_DEFAULTS],
  ['money', MONEY_DEFAULTS],
  // The second copy waits to be added.
  ['money_2', { ...MONEY_DEFAULTS, hidden: true }],
  ['spending', SPENDING_DEFAULTS],
  ['summary', { ...SIZE_DEFAULTS, hidden: true }],
  ['chart', { ...CHART_DEFAULTS, hidden: true }],
  ['notifications', NOTIFICATION_DEFAULTS],
  ['usage', SIZE_DEFAULTS],
  ['missing', SIZE_DEFAULTS],
  // Wait to be added.
  ['regular_upcoming', { ...SIZE_DEFAULTS, hidden: true }],
  ['regular_changes', { ...SIZE_DEFAULTS, hidden: true }],
  ['recent', RECENT_DEFAULTS],
  ['accounts', ACCOUNTS_DEFAULTS],
  ['transfers', TRANSFERS_DEFAULTS],
  ['review', REVIEW_DEFAULTS],
  ['currency', CURRENCY_DEFAULTS],
  ['net_worth', CURRENCY_DEFAULTS],
]);

export const settingsFor = (saved, id) => ({
  ...(DEFAULTS.get(id) ?? { hidden: false }),
  ...saved[id],
});

const titled = (widget, saved) =>
  widget.type === 'money'
    ? { ...widget, title: MONEY_TITLES.get(settingsFor(saved, widget.id).view) }
    : widget;

/** All widgets in the saved order; any it does not name come last. */
export function ordered(saved) {
  const names = saved.order ?? [];
  const rank = ({ id }) => (names.includes(id) ? names.indexOf(id) : names.length);
  return [...WIDGETS].sort((a, b) => rank(a) - rank(b)).map((widget) => titled(widget, saved));
}

/** What can still be added: each type with a copy that is not on the page. */
export function addable(saved) {
  const hidden = WIDGETS.filter(({ id }) => settingsFor(saved, id).hidden);
  const first = hidden.filter(
    (widget, at) => hidden.findIndex((w) => w.type === widget.type) === at,
  );
  return first.map(({ id, type, icon, title }) => ({
    value: id,
    label: type === 'money' ? 'Money in / Money out' : title,
    icon,
  }));
}

/** The layout with a widget put back, at the end and wherever there is room. */
export function added(saved, id) {
  const others = ordered(saved)
    .map((widget) => widget.id)
    .filter((each) => each !== id);
  const settings = { ...saved[id], hidden: false, column: undefined };
  return { ...saved, [id]: settings, order: [...others, id] };
}

export const columnsOf = (widget, saved) =>
  SIZES.find((size) => size.value === settingsFor(saved, widget.id).size).columns;
