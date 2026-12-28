/** Calendar dates as `yyyy-mm-dd` text, worked out in UTC so no time zone can shift them. */
export const MONTHS = [
  'January',
  'February',
  'March',
  'April',
  'May',
  'June',
  'July',
  'August',
  'September',
  'October',
  'November',
  'December',
];

export const toDate = (iso) => new Date(`${iso}T00:00:00Z`);
export const toIso = (date) => date.toISOString().slice(0, 10);

export function todayIso() {
  const now = new Date();
  return toIso(new Date(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())));
}

export function addDays(iso, days) {
  const date = toDate(iso);
  date.setUTCDate(date.getUTCDate() + days);
  return toIso(date);
}

/** The same day in another month, or that month's last day if it is shorter. */
export function inMonth(iso, year, month) {
  const last = new Date(Date.UTC(year, month + 1, 0)).getUTCDate();
  return toIso(new Date(Date.UTC(year, month, Math.min(toDate(iso).getUTCDate(), last))));
}

export function addMonths(iso, months) {
  const date = toDate(iso);
  return inMonth(iso, date.getUTCFullYear(), date.getUTCMonth() + months);
}

export const show = (iso) => iso.split('-').reverse().join('/');

/**
 * `text` with the `/`s of `dd/mm/yyyy` put in as digits are added to `before`.
 * Deletions, edits in the middle and other formats are left as they are.
 */
export function mask(text, before) {
  const added = text.length > before.length && (text.startsWith(before) || /^\d+$/.test(text));
  if (!added || !/^[\d/]+$/.test(text)) return text;
  const split = text
    .replace(/\/{2,}/g, '/')
    .replace(/^(\d{2})(?=\d)/, '$1/')
    .replace(/^(\d{1,2}\/\d{2})(?=\d)/, '$1/')
    .replace(/^(\d{1,2}\/\d{1,2}\/\d{4}).+/, '$1');
  return /^(\d{1,2}\/)?\d{2}$/.test(split) ? `${split}/` : split;
}

/** `dd/mm/yyyy` or `yyyy-mm-dd` as `yyyy-mm-dd`; empty when it is not a real date. */
export function parse(text) {
  const typed = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(text.trim());
  const iso = typed
    ? `${typed[3]}-${typed[2].padStart(2, '0')}-${typed[1].padStart(2, '0')}`
    : text.trim();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(iso)) return '';
  const date = toDate(iso);
  return !Number.isNaN(date.getTime()) && toIso(date) === iso ? iso : '';
}

export const spoken = (iso) =>
  `${toDate(iso).getUTCDate()} ${MONTHS[toDate(iso).getUTCMonth()]} ${toDate(iso).getUTCFullYear()}`;

/** The weeks to draw for a month, Monday first; `null` fills the days outside it. */
export function monthDays(iso) {
  const first = toDate(`${iso.slice(0, 7)}-01`);
  const blanks = (first.getUTCDay() + 6) % 7;
  const length = new Date(
    Date.UTC(first.getUTCFullYear(), first.getUTCMonth() + 1, 0),
  ).getUTCDate();
  const days = Array.from({ length }, (_, i) => addDays(toIso(first), i));
  return [...Array(blanks).fill(null), ...days];
}

/** Whole years from `born` (`yyyy-mm-dd`) to today, or null without a date. */
export function ageOn(born) {
  if (!born) return null;
  const today = todayIso();
  const years = Number(today.slice(0, 4)) - Number(born.slice(0, 4));
  return today.slice(5) < born.slice(5) ? years - 1 : years;
}
