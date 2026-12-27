const compare = (first, second) => first.localeCompare(second, undefined, { numeric: true });

/** Table rows ordered by one of their `values`, empty values last and ties by name. */
export function sortRows(rows, { column, descending }) {
  const direction = descending ? -1 : 1;
  return [...rows].sort((first, second) => {
    const a = Reflect.get(first.values, column);
    const b = Reflect.get(second.values, column);
    if (!a !== !b) return a ? -1 : 1;
    return direction * compare(a, b) || compare(first.values.name, second.values.name);
  });
}
