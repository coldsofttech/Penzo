import { useEffect, useState } from 'react';

/** What `load` answers, or `empty` until it does, with the reason if it fails. */
export function useLoaded(load, empty) {
  const [state, setState] = useState({ value: empty, error: '' });
  useEffect(() => {
    let current = true;
    load().then(
      (value) => current && setState({ value, error: '' }),
      (error) => current && setState((before) => ({ ...before, error: error.message })),
    );
    return () => {
      current = false;
    };
  }, [load]);
  return state;
}
