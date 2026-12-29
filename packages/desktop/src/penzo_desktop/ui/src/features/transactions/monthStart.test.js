import { afterEach, expect, test } from 'vitest';
import { periodFilters, setMonthStartDay, setWeekStartDay } from './periods.js';

afterEach(() => setMonthStartDay(1));

const range = (period, today) => {
  const { date_from, date_to } = periodFilters(period, today);
  return [date_from, date_to];
};

test('months, quarters and years count from the start day', () => {
  setMonthStartDay(25);
  expect(range('month_to_date', '2026-03-10')).toEqual(['2026-02-25', '2026-03-10']);
  expect(range('month_to_date', '2026-03-25')).toEqual(['2026-03-25', '2026-03-25']);
  expect(range('last_month', '2026-03-10')).toEqual(['2026-01-25', '2026-02-24']);
  expect(range('quarter_to_date', '2026-03-10')).toEqual(['2026-01-25', '2026-03-10']);
  expect(range('year_to_date', '2026-01-10')).toEqual(['2025-01-25', '2026-01-10']);
});

test('the 1st keeps calendar months', () => {
  expect(range('last_month', '2026-03-10')).toEqual(['2026-02-01', '2026-02-28']);
});

test('weeks count from the week start day', () => {
  setWeekStartDay(6);
  // 2026-03-10 is a Tuesday, so its week began on Sunday the 8th.
  expect(range('week_to_date', '2026-03-10')).toEqual(['2026-03-08', '2026-03-10']);
  expect(range('week_to_date', '2026-03-08')).toEqual(['2026-03-08', '2026-03-08']);
  setWeekStartDay(0);
  expect(range('week_to_date', '2026-03-10')).toEqual(['2026-03-09', '2026-03-10']);
});
