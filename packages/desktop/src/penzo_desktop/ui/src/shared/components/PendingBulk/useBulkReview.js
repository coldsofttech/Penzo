import { useState } from 'react';
import { useSelection } from '../../../hooks/useSelection.js';

/**
 * The ticked rows of one page of pending entries. `run` does a bulk action, which resolves to
 * the entries refused, and leaves those ticked with why. Null means nothing was done.
 */
export function useBulkReview(rows, keyOf, pageKey) {
  const { ids, set, toggle } = useSelection(pageKey);
  const [failures, setFailures] = useState([]);
  const chosen = rows.filter((row) => ids.has(keyOf(row)));
  const all = (ticked) => set(ticked ? rows.map(keyOf) : []);
  const run = async (action) => {
    setFailures([]);
    const refused = await action(chosen);
    if (!refused) return;
    setFailures(refused);
    set(refused.map((each) => each.key));
  };
  return { ids, toggle, all, chosen, failures, run };
}
