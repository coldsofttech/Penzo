import { useCallback, useState } from 'react';

/** Run an async action, keeping its error message and whether it is still running. */
export function useAction() {
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const run = useCallback(async (action) => {
    setError('');
    setBusy(true);
    try {
      await action();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }, []);

  const clear = useCallback(() => setError(''), []);

  return { run, error, busy, clear };
}
