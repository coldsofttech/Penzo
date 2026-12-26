export const TYPE_ICONS = new Map([
  ['current', 'bank'],
  ['savings', 'piggy-bank'],
  ['credit', 'credit-card'],
  ['cash', 'cash-stack'],
  ['wallet', 'wallet2'],
  ['other', 'folder'],
]);

export const ACCOUNT_TYPES = [
  { value: 'current', label: 'Current' },
  { value: 'savings', label: 'Savings' },
  { value: 'credit', label: 'Credit card or finance' },
  { value: 'cash', label: 'Cash' },
  { value: 'wallet', label: 'Digital wallet' },
  { value: 'other', label: 'Other' },
];

/** Types that are always held with an institution, in a known country. */
export const HELD_TYPES = new Set(['current', 'savings', 'credit', 'wallet']);

/** Types whose institution is a bank. */

export const typeLabel = (value) => ACCOUNT_TYPES.find((type) => type.value === value)?.label;

/** The currency offered first for an account's country. */
export const COUNTRY_CURRENCY = new Map([
  ['GB', 'GBP'],
  ['IN', 'INR'],
  ['US', 'USD'],
]);
