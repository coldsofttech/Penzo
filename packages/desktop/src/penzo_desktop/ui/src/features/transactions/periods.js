import {
  addDays,
  addMonths,
  show,
  todayIso,
  toDate,
} from '../../shared/components/DateField/dates.js';

// The family's month start day, which every month, quarter and year period counts from.
let startDay = 1;

export const setMonthStartDay = (day = 1) => {
  startDay = day;
};

// The family's week start day, from 0 for Monday to 6 for Sunday.
let firstWeekday = 0;

export const setWeekStartDay = (day = 0) => {
  firstWeekday = day;
};

export const monthStartDay = () => startDay;

/** The day `month` (`yyyy-mm`) starts on. */
export const monthStartIn = (month) => `${month}-${String(startDay).padStart(2, '0')}`;

/** The first day of the month `back` months before the one `today` is in. */
export const monthStart = (today, back = 0) => {
  const early = Number(today.slice(8)) < startDay ? 1 : 0;
  return addMonths(monthStartIn(today.slice(0, 7)), -back - early);
};
/** The first day of the week `today` is in. */
export const weekStart = (today) =>
  addDays(today, -((toDate(today).getUTCDay() + 6 - firstWeekday) % 7));
const quarterStart = (today) => {
  const start = monthStart(today);
  return addMonths(start, -(toDate(start).getUTCMonth() % 3));
};
const yearStart = (today) => monthStartIn(`${monthStart(today).slice(0, 4)}-01`);

const lastDays = (days) => (today) => [addDays(today, 1 - days), today];
const lastMonths = (months) => (today) => [addDays(addMonths(today, -months), 1), today];
const toToday = (start) => (today) => [start(today), today];
/** The whole period before the one that `start` finds. */
const previous = (start) => (today) => {
  const end = addDays(start(today), -1);
  return [start(end), end];
};

const PERIODS = [
  ['today', 'Today', lastDays(1)],
  ['yesterday', 'Yesterday', (today) => [addDays(today, -1), addDays(today, -1)]],
  ['last_7_days', 'Last 7 days', lastDays(7)],
  ['last_30_days', 'Last 30 days', lastDays(30)],
  ['last_3_months', 'Last 3 months', lastMonths(3)],
  ['last_6_months', 'Last 6 months', lastMonths(6)],
  ['last_12_months', 'Last 12 months', lastMonths(12)],
  ['week_to_date', 'Week to date', toToday(weekStart)],
  ['month_to_date', 'Month to date', toToday(monthStart)],
  ['quarter_to_date', 'Quarter to date', toToday(quarterStart)],
  ['year_to_date', 'Year to date', toToday(yearStart)],
  ['last_week', 'Last week', previous(weekStart)],
  ['last_month', 'Last month', previous(monthStart)],
  ['last_quarter', 'Last quarter', previous(quarterStart)],
  ['last_year', 'Last year', previous(yearStart)],
];

export const PERIOD_OPTIONS = PERIODS.map(([value, label]) => ({ value, label }));

const CUSTOM = 'custom:';

/** A period from one chosen date to another, as a value like any ready-made one. */
export const customPeriod = ({ date_from, date_to }) => `${CUSTOM}${date_from}:${date_to}`;

export const isCustom = (period) => period.startsWith(CUSTOM);

/** The filters that a period sets; no period clears the dates. `today` is `yyyy-mm-dd`. */
export function periodFilters(period, today = todayIso()) {
  const found = PERIODS.find(([value]) => value === period);
  let [date_from, date_to] = found ? found[2](today) : ['', ''];
  if (isCustom(period)) [date_from, date_to] = period.slice(CUSTOM.length).split(':');
  return { period, date_from, date_to };
}

/** What a period is called; a chosen range is called by its dates. */
export function periodLabel(period) {
  if (!isCustom(period)) return PERIOD_OPTIONS.find((each) => each.value === period)?.label;
  const { date_from, date_to } = periodFilters(period);
  return `${show(date_from)} – ${show(date_to)}`;
}
