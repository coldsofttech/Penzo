import { useEffect, useState } from 'react';
import { listAccounts } from '../../api/accounts/index.js';

/** The accounts whose balances can be shown: null while loading. */
export function useAccounts(everyone) {
  const [answer, setAnswer] = useState({ everyone: null, accounts: null, error: '' });
  useEffect(() => {
    let current = true;
    listAccounts(everyone).then(
      (accounts) => current && setAnswer({ everyone, accounts, error: '' }),
      (failed) => current && setAnswer({ everyone, accounts: null, error: failed.message }),
    );
    return () => {
      current = false;
    };
  }, [everyone]);
  return answer.everyone === everyone ? answer : { accounts: null, error: '' };
}
