import { describe, expect, it } from 'vitest';
import { identifierProblems, withinLimits } from './identifierProblems.js';

const rules = {
  identifiers: {
    account_number: { pattern: '[A-Z0-9]{4,34}', message: 'generic' },
    routing_number: { pattern: '[0-9]{9}', message: 'routing', checksum: 'aba' },
  },
  countries: { GB: { pattern: '[0-9]{8}', max_length: 8, iban: 22, message: 'uk' } },
};
const check = (name, value, type = 'current', country = 'GB') =>
  Reflect.get(identifierProblems(rules, [{ name }], { [name]: value }, type, country), name);

describe('identifierProblems', () => {
  it('applies the country rule to bank accounts only', () => {
    expect(check('account_number', '1234 5678')).toBe('');
    expect(check('account_number', 'GB82 WEST 1234 5698 7654 32')).toBe('');
    expect(check('account_number', 'GB83WEST12345698765432')).toBe('uk');
    expect(check('account_number', '2222222222222222222222')).toBe('uk');
    expect(check('account_number', '123456', 'other')).toBe('');
    expect(check('account_number', '123456', 'current', 'FR')).toBe('');
  });

  it('gives the country message however wrong the number is', () => {
    expect(check('account_number', '2')).toBe('uk');
    expect(check('account_number', '2'.repeat(40))).toBe('uk');
  });

  it('stops typing at the longest the rule allows', () => {
    const typed = (before, after) =>
      withinLimits(rules, { account_number: before }, { account_number: after }, 'current', 'GB')
        .account_number;
    expect(typed('12345678', '123456789')).toBe('12345678');
    expect(typed('1234 567', '1234 5678')).toBe('1234 5678');
    expect(typed('GB82WEST1', 'GB82WEST12')).toBe('GB82WEST12');
    expect(typed('123456789', '12345678')).toBe('12345678');
  });

  it('checks the routing number checksum and skips blanks', () => {
    expect(check('routing_number', '011000015')).toBe('');
    expect(check('routing_number', '123456789')).toBe('routing');
    expect(check('routing_number', '  ')).toBeUndefined();
  });
});

it('applies the tighter rule of an account type', () => {
  const rules = {
    identifiers: { account_number: { max_length: 34, pattern: '[0-9]{4,34}', message: 'long' } },
    countries: {},
    types: {
      credit: { account_number: { max_length: 20, pattern: '[0-9]{4,20}', message: 'short' } },
    },
  };
  const fields = [{ name: 'account_number' }];
  const typed = { account_number: '2'.repeat(21) };
  expect(identifierProblems(rules, fields, typed, 'credit', 'GB')).toEqual({
    account_number: 'short',
  });
  const before = { account_number: '2'.repeat(20) };
  expect(withinLimits(rules, before, typed, 'credit', 'GB')).toEqual(before);
});
