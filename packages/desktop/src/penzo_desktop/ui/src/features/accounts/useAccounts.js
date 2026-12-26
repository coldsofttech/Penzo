import { useCallback, useEffect, useState } from 'react';
import {
  getAccountRoom,
  getIdentifierRules,
  listAccounts,
  listCountries,
  listCurrencies,
} from '../../api/accounts/index.js';
import { listInstitutions } from '../../api/institutions/index.js';
import { useAction } from '../../hooks/useAction.js';

/** The profile's accounts, the types with room, the currencies, institutions, countries and rules. */
export function useAccounts() {
  const [data, setData] = useState(null);
  const action = useAction();
  const { run } = action;

  const load = useCallback(async () => {
    const [accounts, room, currencies, institutions, countries, rules] = await Promise.all([
      listAccounts(),
      getAccountRoom(),
      listCurrencies(),
      listInstitutions(),
      listCountries(),
      getIdentifierRules(),
    ]);
    setData({ accounts, room, currencies, institutions, countries, rules });
  }, []);

  useEffect(() => {
    run(load);
  }, [run, load]);

  /** Run a change, then read the accounts again. */
  const change = useCallback(
    (work) =>
      run(async () => {
        await work();
        await load();
      }),
    [run, load],
  );

  return { data, change, load, error: action.error };
}
