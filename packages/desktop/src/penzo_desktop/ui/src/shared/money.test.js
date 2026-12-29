import { describe, expect, it } from 'vitest';
import { formatMoney } from '../features/accounts/import/review.js';
import { formatAmount, toMinor } from './money.js';

const rupee = {
  symbol: '₹',
  exponent: 2,
  decimal_separator: '.',
  thousands_separator: ',',
  digit_groups: [3, 2],
};

describe('amount formats', () => {
  it('groups rupees in lakhs and crores', () => {
    expect(formatAmount(12000000, 'INR')).toBe('₹1,20,000.00');
    expect(formatAmount(-1234567890, 'INR')).toBe('-₹1,23,45,678.90');
    expect(formatMoney(12000000, rupee)).toBe('₹1,20,000.00');
    expect(formatMoney(99999, rupee)).toBe('₹999.99');
  });

  it('keeps others in threes', () => {
    expect(formatAmount(12000000, 'GBP')).toBe('£120,000.00');
    expect(formatMoney(12000000, { ...rupee, digit_groups: undefined })).toBe('₹120,000.00');
  });

  it('reads a typed amount grouped either way', () => {
    expect(toMinor('1,20,000', 2)).toBe(12000000);
    expect(toMinor('120,000.00', 2)).toBe(12000000);
  });
});
