import { describe, expect, it } from 'vitest';
import { NO_FILTERS, countryChoices, filterInstitutions } from './filters.js';

const ALL = [
  { name: 'SBI', countries: ['IN'] },
  { name: 'NatWest', countries: ['GB'] },
  { name: 'PayPal', countries: [] },
];
const names = (country) =>
  filterInstitutions(ALL, { ...NO_FILTERS, country }).map((each) => each.name);

describe('the country filter', () => {
  it('offers Everywhere, which finds only what has no country', () => {
    expect(countryChoices(ALL).at(-1)).toEqual({ value: 'everywhere', label: 'Everywhere' });
    expect(names('everywhere')).toEqual(['PayPal']);
  });

  it('includes what is offered everywhere under each country', () => {
    expect(names('IN')).toEqual(['SBI', 'PayPal']);
  });

  it('leaves Everywhere out when every entry has a country', () => {
    expect(countryChoices(ALL.slice(0, 2)).map((each) => each.value)).not.toContain('everywhere');
  });
});
