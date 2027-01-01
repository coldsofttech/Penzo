/**
 * The columns that can be picked. Details shows until Merchant or Description is picked,
 * which splits it into those two.
 */
export const COLUMNS = [
  ['date', 'Date'],
  ['merchant', 'Merchant'],
  ['description', 'Description'],
  ['category', 'Category'],
  ['subcategory', 'Sub-category'],
  ['account', 'Account'],
  ['note', 'Notes'],
  ['currency', 'Currency'],
  ['amount', 'Amount'],
];

export const splitsDetails = (shows) => shows('merchant') || shows('description');

/** What shows until the profile chooses; the other columns are opted into. */
export const DEFAULT_COLUMNS = ['date', 'category', 'account', 'amount'];
