import { describe, expect, it } from 'vitest';
import { PERIOD_OPTIONS, periodFilters } from './periods.js';

const range = (period, today = '2026-05-31') => {
  const { date_from, date_to } = periodFilters(period, today);
  return [date_from, date_to];
};

describe('periodFilters', () => {
  it.each([
    ['today', '2026-05-31', '2026-05-31'],
    ['yesterday', '2026-05-30', '2026-05-30'],
    ['last_7_days', '2026-05-25', '2026-05-31'],
    ['last_30_days', '2026-05-02', '2026-05-31'],
    ['last_3_months', '2026-03-01', '2026-05-31'],
    ['last_6_months', '2025-12-01', '2026-05-31'],
    ['last_12_months', '2025-06-01', '2026-05-31'],
    ['week_to_date', '2026-05-25', '2026-05-31'],
    ['month_to_date', '2026-05-01', '2026-05-31'],
    ['quarter_to_date', '2026-04-01', '2026-05-31'],
    ['year_to_date', '2026-01-01', '2026-05-31'],
    ['last_week', '2026-05-18', '2026-05-24'],
    ['last_month', '2026-04-01', '2026-04-30'],
    ['last_quarter', '2026-01-01', '2026-03-31'],
    ['last_year', '2025-01-01', '2025-12-31'],
  ])('works out %s', (period, from, to) => {
    expect(range(period)).toEqual([from, to]);
  });

  it('crosses into the year before', () => {
    expect(range('last_month', '2026-01-15')).toEqual(['2025-12-01', '2025-12-31']);
    expect(range('last_quarter', '2026-02-15')).toEqual(['2025-10-01', '2025-12-31']);
  });

  it('clears the dates for any time', () => {
    expect(range('')).toEqual(['', '']);
    expect(PERIOD_OPTIONS).toHaveLength(15);
  });
});
