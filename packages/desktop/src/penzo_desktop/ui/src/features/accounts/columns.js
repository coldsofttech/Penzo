// The table's columns besides Name, which is always shown.
export const COLUMNS = [
  ['institution', 'Bank or company'],
  ['country', 'Country'],
  ['type', 'Type'],
  ['currency', 'Currency'],
  ['balance', 'Balance'],
  ['number', 'Account number'],
  ['code', 'Sort code'],
  ['card', 'Card ending'],
  ['email', 'Email'],
  ['added', 'Added'],
];

/** What the table shows until the profile chooses otherwise. */
export const DEFAULT_COLUMNS = ['institution', 'country', 'type', 'currency', 'balance'];

/** The columns that hold account details, which are masked. */
export const DETAIL_COLUMNS = new Set(['number', 'code', 'card', 'email']);
