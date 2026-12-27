import { useCallback, useEffect, useState } from 'react';
import {
  categoriesApi,
  getCategoryPlan,
  merchantsApi,
  rulesApi,
} from '../../api/categories/index.js';
import { useAction } from '../../hooks/useAction.js';

const SOURCES = { category: categoriesApi, merchant: merchantsApi, rule: rulesApi };

/** Categories, merchants to merge into and, for the admin, what waits for approval. */
export function useCategories(admin) {
  const [data, setData] = useState(null);
  const action = useAction();
  const { run } = action;

  const load = useCallback(async () => {
    const [categories, merchants, plan] = await Promise.all([
      categoriesApi.list(),
      merchantsApi.list(),
      getCategoryPlan(),
    ]);
    // Only the admin may read what is waiting.
    const waiting = admin
      ? await Promise.all(
          Object.entries(SOURCES).map(async ([kind, api]) =>
            (await api.pending()).map((each) => ({ ...each, kind })),
          ),
        )
      : [];
    setData({ categories, merchants, plan, pending: waiting.flat() });
  }, [admin]);

  useEffect(() => {
    run(load);
  }, [run, load]);

  return { data, load, run, error: action.error };
}
