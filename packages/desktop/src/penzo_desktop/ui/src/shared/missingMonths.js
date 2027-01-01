/** The months to list: when only warning, a notice closed for all of them stays closed. */
export const shownMonths = (mode, missing, closed = []) =>
  mode === 'warn' && missing.every((month) => closed.includes(month)) ? [] : missing;

const NAMES = new Intl.DateTimeFormat('en-GB', { month: 'long', year: 'numeric', timeZone: 'UTC' });

/** `yyyy-mm` as it reads, such as "November 2026". */
export const monthName = (month) => NAMES.format(new Date(`${month}-01T00:00:00Z`));
