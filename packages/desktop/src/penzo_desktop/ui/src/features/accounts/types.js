import { ACCOUNT_TYPES } from '../../shared/accountIcons.js';

export { ACCOUNT_TYPES, TYPE_ICONS } from '../../shared/accountIcons.js';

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
