import { useCallback, useEffect, useState } from 'react';
import { listCountries } from '../../api/accounts/index.js';
import { listInstitutions } from '../../api/institutions/index.js';
import { useAction } from '../../hooks/useAction.js';

/** Every institution the family can use, shipped and custom. */
export function useInstitutions() {
  const [institutions, setInstitutions] = useState(null);
  const [countries, setCountries] = useState([]);
  const action = useAction();
  const { run } = action;

  const load = useCallback(async () => {
    const [list, codes] = await Promise.all([listInstitutions(), listCountries()]);
    setInstitutions(list);
    setCountries(codes);
  }, []);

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

  return { institutions, countries, change, load, error: action.error };
}
