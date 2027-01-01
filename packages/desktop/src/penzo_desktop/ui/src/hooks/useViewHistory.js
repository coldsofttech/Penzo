import { useCallback, useState } from 'react';

const START = { entries: [{ view: 'home', target: null }], index: 0, visit: 0 };

/**
 * The page shown and those visited before it.
 * `visit` counts every move, so choosing a page again starts it afresh.
 */
export function useViewHistory() {
  const [state, setState] = useState(START);

  const open = useCallback((view, target = null) => {
    setState(({ entries, index, visit }) => ({
      entries: [...entries.slice(0, index + 1), { view, target }],
      index: index + 1,
      visit: visit + 1,
    }));
  }, []);

  const step = useCallback((by) => {
    setState((current) => {
      const index = current.index + by;
      if (index < 0 || index >= current.entries.length) return current;
      return { ...current, index, visit: current.visit + 1 };
    });
  }, []);

  const reset = useCallback(() => setState(START), []);

  const { view, target } = state.entries[state.index];
  return { view, target, visit: state.visit, open, step, reset };
}
