const compare = (first, second) =>
  typeof first === 'number' && typeof second === 'number'
    ? first - second
    : String(first).localeCompare(String(second), undefined, { numeric: true });
const missing = (value) => !value && value !== 0;

/** Table rows ordered by one of their `values`, empty values last and ties by name. */
export function sortRows(rows, { column, descending }) {
  const direction = descending ? -1 : 1;
  return [...rows].sort((first, second) => {
    const a = Reflect.get(first.values, column);
    const b = Reflect.get(second.values, column);
    if (missing(a) !== missing(b)) return missing(a) ? 1 : -1;
    return direction * compare(a, b) || compare(first.values.name, second.values.name);
  });
}
