import { useCallback, useEffect, useState } from 'react';
import { listAvatars, listDueForAdulthood, listProfiles } from '../../api/profiles/index.js';
import { useAction } from '../../hooks/useAction.js';

/** The family's profiles, the avatars and the juniors due to become adults. */
export function useProfiles() {
  const [data, setData] = useState(null);
  const action = useAction();
  const { run } = action;

  const load = useCallback(async () => {
    const [profiles, due, avatars] = await Promise.all([
      listProfiles(),
      listDueForAdulthood(),
      listAvatars(),
    ]);
    setData({ profiles, due, avatars });
  }, []);

  useEffect(() => {
    run(load);
  }, [run, load]);

  /** Run a change, then read the profiles again. */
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
