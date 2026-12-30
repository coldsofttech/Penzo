import { useEffect, useState } from 'react';
import { getImport } from '../../../api/transactions/transactions.js';

/** What is left of the statement a row came from, or null until it has arrived or without an id. */
export function useImportOf(id, onError) {
  const [found, setFound] = useState(null);
  useEffect(() => {
    if (!id) return undefined;
    let current = true;
    getImport(id)
      .then((result) => current && setFound(result))
      .catch((error) => current && onError?.(error));
    return () => {
      current = false;
    };
    // Read once for each row: a new `onError` on every render must not read again.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);
  return found;
}
