// `columns` is how many of the home page's three a size takes.
export const SIZES = [
  { value: 'square', label: 'Square: summary only', columns: 1 },
  { value: 'tall', label: 'Tall: summary above list', columns: 1 },
  { value: 'wide', label: 'Wide: summary beside list', columns: 2 },
  { value: 'large', label: 'Large: 2 x 2', columns: 2 },
  { value: 'full', label: 'Full width', columns: 3 },
];

export const SPENDING_DEFAULTS = {
  size: 'tall',
  parts: 'both',
  count: 5,
  period: '',
  currency: '',
  scope: 'own',
  hidden: false,
};

export const BALANCE_DEFAULTS = {
  size: 'tall',
  show: 'type',
  excluded: [],
  currency: '',
  scope: 'own',
  hidden: false,
};

export const SIZE_DEFAULTS = { size: 'tall', hidden: false };

export const NOTIFICATION_DEFAULTS = { ...SIZE_DEFAULTS, count: 5 };

export const CHART_DEFAULTS = {
  ...SIZE_DEFAULTS,
  kind: 'donut',
  by: 'category',
  currency: '',
  details: true,
};

export const MONEY_DEFAULTS = {
  size: 'tall',
  view: 'both',
  show: 'total',
  period: '',
  currency: '',
  scope: 'own',
  hidden: false,
};

export const ACCOUNTS_DEFAULTS = {
  size: 'tall',
  sort: 'balance',
  excluded: [],
  scope: 'own',
  trend: false,
  grouped: false,
  hidden: true,
};

export const RECENT_DEFAULTS = {
  size: 'wide',
  count: 5,
  account: '',
  scope: 'own',
  hidden: false,
};

export const TRANSFERS_DEFAULTS = { size: 'tall', scope: 'own', routes: false, hidden: true };

export const CURRENCY_DEFAULTS = {
  size: 'wide',
  period: '',
  currency: '',
  scope: 'own',
  hidden: true,
};

export const REVIEW_DEFAULTS = { size: 'tall', hidden: true };
