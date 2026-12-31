import { useState } from 'react';
import { useSort } from './useSort.js';

/**
 * The sort, filters and page of a list. Sorting, filtering or resizing returns to the first page.
 * The page size is `defaultSize` until another is picked on the list itself.
 */
export function useListState(noFilters, defaultSize, sortedBy = 'name', descending = false) {
  const [sort, sortColumn] = useSort(sortedBy, descending);
  const [filters, setFilterValues] = useState(noFilters);
  const [page, setPage] = useState(0);
  const [picked, setPicked] = useState(null);
  const size = picked ?? defaultSize;

  const firstPage =
    (change) =>
    (...values) => {
      change(...values);
      setPage(0);
    };

  return {
    sort,
    sortBy: firstPage(sortColumn),
    filters,
    setFilters: firstPage(setFilterValues),
    paging: { page, setPage, size, setSize: firstPage(setPicked) },
  };
}
