import { addDays, addMonths, todayIso } from '../../shared/components/DateField/dates.js';
import { monthStart, monthStartIn, weekStart } from '../transactions/periods.js';

const YEARS = 10;
const NAMES = new Intl.DateTimeFormat('en-GB', { month: 'long', timeZone: 'UTC' });

export const MONTH_OPTIONS = Array.from({ length: 12 }, (_, at) => ({
  value: String(at + 1).padStart(2, '0'),
  label: NAMES.format(new Date(Date.UTC(2000, at, 1))),
}));

/** The month and year that today belongs to, by the family's month start day. */
export function currentChoice(today = todayIso()) {
  const start = monthStart(today);
  const year = start.slice(0, 4);
  const month = start.slice(5, 7);
  return { year, month, date: today, date_from: start, date_to: today };
}

export const yearOptions = (current) =>
  Array.from({ length: YEARS }, (_, back) => {
    const year = String(Number(current) - back);
    return { value: year, label: year };
  });

/** The first and last day of what is chosen. Months and years are named by the day they start. */
export function reportRange(view, { year, month, date, date_from, date_to }) {
  if (view === 'day') return { date_from: date, date_to: date };
  if (view === 'week') {
    const first = weekStart(date);
    return { date_from: first, date_to: addDays(first, 6) };
  }
  if (view === 'custom') return { date_from, date_to };
  const first = monthStartIn(`${year}-${view === 'year' ? '01' : month}`);
  const last = addDays(addMonths(first, view === 'year' ? 12 : 1), -1);
  return { date_from: first, date_to: last };
}
