// The table's columns besides Notification, which is always shown.
export const COLUMNS = [
  ['type', 'Type'],
  ['details', 'Details'],
  ['status', 'Status'],
  ['added', 'Added'],
];

/** What the table shows until the profile chooses otherwise. */
export const DEFAULT_COLUMNS = COLUMNS.map(([column]) => column);
