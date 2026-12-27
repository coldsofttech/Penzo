import { useCallback, useEffect, useState } from 'react';
import {
  getAccountRoom,
  getIdentifierRules,
  listAccounts,
  listCountries,
  listCurrencies,
} from '../../api/accounts/index.js';
import { listInstitutions } from '../../api/institutions/index.js';
import { listProfiles } from '../../api/profiles/index.js';
import { useAction } from '../../hooks/useAction.js';
import { withOwners } from './owners.js';

/**
 * The profile's accounts (every profile's, named, when `admin` is its id), the types with room, the currencies, institutions, countries and rules.
 */
export function useAccounts(admin) {
  const [data, setData] = useState(null);
  const action = useAction();
  const { run } = action;

  const load = useCallback(async () => {
    const [listed, room, currencies, institutions, countries, rules, profiles] = await Promise.all([
      listAccounts(Boolean(admin)),
      getAccountRoom(),
      listCurrencies(),
      listInstitutions(),
      listCountries(),
      getIdentifierRules(),
      admin ? listProfiles() : null,
    ]);
    const owned = profiles ? withOwners(listed, profiles, admin) : { accounts: listed };
    setData({ ...owned, room, currencies, institutions, countries, rules });
  }, [admin]);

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
