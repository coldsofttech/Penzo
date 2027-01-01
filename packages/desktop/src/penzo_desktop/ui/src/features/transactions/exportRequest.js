import { toQuery } from './query.js';

/** What to export: the list's filters and sort, over every page, with the columns shown. */
export function exportRequest({ filters, sort }, columns, everyone, accountId) {
  const asked = accountId ? { ...filters, account_id: accountId } : filters;
  const query = toQuery(asked, { page: 0, size: 1 }, sort, everyone);
  for (const name of ['page', 'page_size', 'sort', 'descending', 'everyone']) delete query[name];
  return {
    filters: query,
    columns,
    sort: sort.column,
    descending: sort.descending,
    everyone,
  };
}
