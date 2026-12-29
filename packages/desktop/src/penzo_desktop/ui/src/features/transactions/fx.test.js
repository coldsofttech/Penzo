import { describe, expect, it } from 'vitest';
import { fxDetails, fxView } from './fx.js';

const inr = { currency: 'INR' };
const gbp = { currency: 'GBP' };
const out = { direction: 'out', amount: '1000', fee: '5', received: '', rate: '' };

describe('fxView', () => {
  it('works the rate out from what arrives after the fee', () => {
    const view = fxView({ ...out, received: '104475' }, 'GBP', inr);

    expect(view).toMatchObject({ from: 'GBP', to: 'INR', rate: '105' });
  });

  it('works the amount out from a rate', () => {
    expect(fxView({ ...out, rate: '105.25' }, 'GBP', inr).received).toBe('104723.75');
  });

  it('works out what was sent when entered from the receiving side', () => {
    const values = { ...out, direction: 'in', amount: '104475', rate: '105' };

    expect(fxView(values, 'INR', gbp)).toMatchObject({ from: 'GBP', received: '1000.00' });
  });

  it('keeps small rates to eight digits', () => {
    const values = { ...out, amount: '104475', fee: '', received: '995' };

    expect(fxView(values, 'INR', gbp).rate).toBe('0.0095238095');
  });
});

describe('fxDetails', () => {
  it('sends the typed rate or else the amount, with the fee', () => {
    expect(fxDetails({ ...out, rate: '105' }, 'GBP', inr)).toEqual({
      transfer_fee_minor: 500,
      transfer_rate: '105',
    });
    expect(fxDetails({ ...out, fee: '', received: '10' }, 'GBP', inr)).toEqual({
      transfer_fee_minor: 0,
      transfer_amount_minor: 1000,
    });
  });

  it.each([
    [{ fee: 'x' }, 'Enter the fee in GBP.'],
    [{ rate: '0' }, 'Enter a rate above zero.'],
    [{}, 'Enter the amount in INR.'],
  ])('refuses %o', (changes, message) => {
    expect(() => fxDetails({ ...out, ...changes }, 'GBP', inr)).toThrow(message);
  });
});
