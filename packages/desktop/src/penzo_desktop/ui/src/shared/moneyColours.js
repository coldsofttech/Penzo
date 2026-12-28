export const SWATCHES = [
  ['green', 'Green'],
  ['red', 'Red'],
  ['blue', 'Blue'],
  ['purple', 'Purple'],
  ['orange', 'Orange'],
  ['grey', 'Grey'],
];

export const KINDS = [
  ['in', 'Money in'],
  ['out', 'Money out'],
  ['transfer', 'Transfers'],
];

export const DEFAULT_COLOURS = { in: 'green', out: 'grey', transfer: 'blue' };

/** The class that colours an amount. Nothing moved has no colour. */
export function moneyTone(amount, transfer = false) {
  if (transfer) return 'money-transfer';
  if (amount === 0) return '';
  return amount > 0 ? 'money-in' : 'money-out';
}
