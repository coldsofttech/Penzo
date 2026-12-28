import { useEffect, useState } from 'react';
import { getGettingStarted } from '../../../api/home/index.js';

/** The profile's first steps: `steps` is null while loading and once all are done. */
export function useGettingStarted() {
  const [answer, setAnswer] = useState({ steps: null, error: '' });
  useEffect(() => {
    let current = true;
    getGettingStarted().then(
      ({ finished, steps }) => current && setAnswer({ steps: finished ? null : steps, error: '' }),
      (failed) => current && setAnswer({ steps: null, error: failed.message }),
    );
    return () => {
      current = false;
    };
  }, []);
  return answer;
}
