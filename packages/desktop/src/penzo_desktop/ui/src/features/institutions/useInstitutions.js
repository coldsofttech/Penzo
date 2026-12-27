import { useCallback, useEffect, useState } from 'react';
import { listCountries } from '../../api/accounts/index.js';
import { listInstitutions, listPending } from '../../api/institutions/index.js';
import { useAction } from '../../hooks/useAction.js';

/** Every institution the family can use, shipped and custom. */
export function useInstitutions(admin) {
  const [institutions, setInstitutions] = useState(null);
  const [countries, setCountries] = useState([]);
  const [pending, setPending] = useState([]);
  const action = useAction();
  const { run } = action;

  const load = useCallback(async () => {
    const [list, codes, waiting] = await Promise.all([
      listInstitutions(),
      listCountries(),
      // Only the admin may read what is waiting.
      admin ? listPending() : [],
    ]);
    setInstitutions(list);
    setCountries(codes);
    setPending(waiting);
  }, [admin]);

  useEffect(() => {
    run(load);
  }, [run, load]);

  /** Run a change, then read the institutions again. */
  const change = useCallback(
    (work) =>
      run(async () => {
        await work();
        await load();
      }),
    [run, load],
  );

  return { institutions, countries, pending, change, load, error: action.error };
}
