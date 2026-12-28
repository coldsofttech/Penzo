export const NO_FILTERS = {
  search: '',
  period: '',
  date_from: '',
  date_to: '',
  account_id: '',
  category_id: '',
  merchant: '',
  min_amount: '',
  max_amount: '',
  direction: '',
  missing: [],
};

const AMOUNT = /^\d{1,13}(\.\d{0,3})?$/;

/** An amount typed to filter by, or empty while it is not one yet. */
const amount = (text) => (AMOUNT.test(text.trim()) ? text.trim().replace(/\.$/, '') : '');

/** What the server is asked for. Pages count from 0 here and from 1 there. */
export function toQuery(filters, { page, size }, sort, everyone) {
  // The period only fills the dates, and `missing` is sent as one flag each.
  const asked = { ...filters };
  delete asked.period;
  delete asked.missing;
  return {
    ...asked,
    ...Object.fromEntries(filters.missing.map((name) => [name, true])),
    search: filters.search.trim(),
    min_amount: amount(filters.min_amount),
    max_amount: amount(filters.max_amount),
    page: page + 1,
    page_size: size,
    sort: sort.column,
    ...(sort.descending ? {} : { descending: 'false' }),
    everyone,
  };
}
