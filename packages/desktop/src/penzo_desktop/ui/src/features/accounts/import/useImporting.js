import { useState } from 'react';

/**
 * Whether a statement is being imported: `importing` is true, or the id of the account it was
 * started from. `done` with an account's id then opens that account.
 */
export function useImporting(open) {
  const [importing, setImporting] = useState(false);
  const done = (accountId) => {
    setImporting(false);
    if (accountId) open(accountId);
  };
  // A click passes its event, which names no account.
  const start = (from) => setImporting(typeof from === 'string' ? from : true);
  return { importing, start, done };
}
