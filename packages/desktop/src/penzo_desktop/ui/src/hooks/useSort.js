import { useState } from 'react';

/** The column a table is sorted by. Picking the same column again reverses it. */
export function useSort(initial, descending = false) {
  const [sort, setSort] = useState({ column: initial, descending });
  const sortBy = (column) =>
    setSort((last) => ({ column, descending: last.column === column && !last.descending }));
  return [sort, sortBy];
}
