import { describe, expect, it } from 'vitest';
import { balanceParts, preview } from './opening.js';

describe('the balance of an account', () => {
  it.each([
    [500, 'current', 'Balance', '£5.00'],
    [-500, 'savings', 'Overdrawn', '£5.00'],
    [-500, 'credit', 'Owed', '£5.00'],
    [0, 'credit', 'Owed', '£0.00'],
    [500, 'credit', 'In credit', '£5.00'],
  ])('words %i on a %s account', (minor, type, label, amount) => {
    expect(balanceParts(minor, type, 'GBP')).toMatchObject({ label, amount });
  });

  it('previews the net of transactions when there is no opening balance', () => {
    const account = { balance_minor: null, balance_date: null, net_minor: -250, net_date: 'd' };
    expect(preview(account, '', '', 'current', 'GBP')).toMatchObject({ net: -250 });
  });
});
