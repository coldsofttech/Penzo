import { toQuery } from './query.js';

const PAGING = ['page', 'page_size', 'sort', 'descending', 'everyone'];

/** What Show in converts for a list: its rows, and the totals of all that the filters match. */
export function showInRequest(rows = [], filters, everyone, accountId) {
  const asked = toQuery(
    accountId ? { ...filters, account_id: accountId } : filters,
    { page: 0, size: 1 },
    { column: 'date', descending: true },
    everyone,
  );
  return {
    page: 'transactions',
    items: rows.map(({ id, amount_minor, currency, date }) => ({
      id,
      amount_minor,
      currency,
      date,
    })),
    totals: {
      everyone: Boolean(everyone),
      filters: Object.fromEntries(Object.entries(asked).filter(([key]) => !PAGING.includes(key))),
    },
  };
}
