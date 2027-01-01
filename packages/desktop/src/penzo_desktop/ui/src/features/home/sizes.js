// A size is a fixed box: how many of the home page's three columns it takes, and how many rows.
export const SIZES = [
  { value: 'square', icon: 'square', label: 'Square: 1 x 1', columns: 1, rows: 1 },
  { value: 'tall', icon: 'phone', label: 'Tall: 1 x 2', columns: 1, rows: 2 },
  { value: 'wide', icon: 'phone-landscape', label: 'Wide: 2 x 1', columns: 2, rows: 1 },
  { value: 'large', icon: 'grid', label: 'Large: 2 x 2', columns: 2, rows: 2 },
  {
    value: 'full',
    icon: 'arrows-expand-vertical',
    label: 'Full width: 3 x 2',
    columns: 3,
    rows: 2,
  },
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
