import { describe, expect, it } from 'vitest';
import {
  DEFAULT_COLUMNS,
  filterMerchants,
  merchantRows,
  NO_MERCHANT_FILTERS,
} from './merchantList.js';

const merchants = [
  { id: '1', name: 'Asda', region: 'uk', system: true },
  { id: '2', name: 'Corner stall', region: null, system: false },
];

describe('merchant type icons', () => {
  it('uses the icon of the type, and a generic one for none or an unknown type', () => {
    const types = [{ key: 'travel', name: 'Travel', icon: 'airplane', available: false }];
    const typed = ['travel', 'gone', null].map((type, id) => ({ id, name: 'A', type }));

    const icons = merchantRows(typed, [], types).map(({ icon }) => icon);

    expect(icons).toEqual(['airplane', 'tag', 'tag']);
  });
});

describe('merchant regions', () => {
  const rows = merchantRows(merchants, [], []);

  it('names the region, with a dash for none', () => {
    expect(rows.map(({ values }) => values.region)).toEqual(['UK', '—']);
  });

  it('filters by region', () => {
    const shown = filterMerchants(rows, { ...NO_MERCHANT_FILTERS, region: 'uk' });
    expect(shown.map(({ merchant }) => merchant.name)).toEqual(['Asda']);
  });

  it('hides the column until it is chosen', () => {
    expect(DEFAULT_COLUMNS).not.toContain('region');
  });
});
