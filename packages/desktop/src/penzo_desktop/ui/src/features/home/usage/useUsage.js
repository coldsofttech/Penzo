import { useEffect, useState } from 'react';
import { getPlanUsage } from '../../../api/license/index.js';

/** How much of each plan limit is used: `rows` is null while loading. */
export function useUsage() {
  const [answer, setAnswer] = useState({ rows: null, error: '' });
  useEffect(() => {
    let current = true;
    getPlanUsage().then(
      (rows) => current && setAnswer({ rows, error: '' }),
      (failed) => current && setAnswer({ rows: null, error: failed.message }),
    );
    return () => {
      current = false;
    };
  }, []);
  return answer;
}
