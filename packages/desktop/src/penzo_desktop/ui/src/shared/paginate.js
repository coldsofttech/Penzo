/** The entries on the page asked for, or on the last page when the list has become shorter. */
export function paginate(entries, { page, size }) {
  const pages = Math.max(1, Math.ceil(entries.length / size));
  const current = Math.min(page, pages - 1);
  const start = current * size;
  return { shown: entries.slice(start, start + size), current, pages, start };
}
