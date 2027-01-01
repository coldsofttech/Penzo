export const NO_FILTERS = { search: '', type: '', status: '' };

/** The profile rows that pass every filter. */
export function filterProfiles(rows, { search, type, status }) {
  const wanted = search.trim().toLocaleLowerCase();
  return rows.filter(
    ({ values }) =>
      (!type || values.type === type) &&
      (!status || values.status === status) &&
      (!wanted || values.name.toLocaleLowerCase().includes(wanted)),
  );
}
