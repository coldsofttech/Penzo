// The review table's rows. Amounts are edited as text and sent as whole minor units.

import { toMinor, toText } from '../../../shared/money.js';

export { toMinor, toText };

// The server's limit for a statement.
const MAX_FILE_BYTES = 10 * 1024 * 1024;

/** The file as base64. */
export function encodeFile(file) {
  if (file.size > MAX_FILE_BYTES) {
    return Promise.reject(new Error('Choose a file of 10 MB or less, such as a shorter period.'));
  }
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(',')[1] ?? '');
    reader.onerror = () => reject(new Error('The file could not be opened.'));
    reader.readAsDataURL(file);
  });
}

/** Rows to review, those needing attention first. */
export function toReview(rows, exponent) {
  const rank = (row) => (row.problem ? 0 : row.duplicate ? 1 : 2);
  return [...rows]
    .sort((a, b) => rank(a) - rank(b))
    .map((row, key) => ({
      ...row,
      key,
      date: row.date ?? '',
      amount: toText(row.amount_minor, exponent),
    }));
}

export const isComplete = (row, exponent) =>
  Boolean(row.date) && toMinor(row.amount, exponent) !== null;

export const toSave = (rows, exponent) =>
  rows.map(({ amount, date, ...row }) => {
    // Only the table uses the key.
    delete row.key;
    return { ...row, date: date || null, amount_minor: toMinor(amount, exponent) };
  });

/** Statements go into your own accounts, unless the plan made one read-only. */
export const canImport = (account) => account.own !== false && !account.read_only;
