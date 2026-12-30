export const NO_FILTERS = { search: '', status: '', read: '' };

/** The notifications that pass every filter. */
export function filterNotifications(items, { search, status, read }) {
  const wanted = search.trim().toLocaleLowerCase();
  return items.filter(
    (each) =>
      (!status || (each.resolved || Boolean(each.outcome)) === (status === 'resolved')) &&
      (!read || each.read === (read === 'read')) &&
      (!wanted ||
        [each.title, each.text].some((text) => text?.toLocaleLowerCase().includes(wanted))),
  );
}
