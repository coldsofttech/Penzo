import { useEffect, useState } from 'react';
import { getLicense } from '../../api/license/index.js';

/** What `pick` says about the license: null until known, `fallback` if it cannot be read. */
export function useLicense(pick, fallback) {
  const [answer, setAnswer] = useState(null);
  useEffect(() => {
    let current = true;
    getLicense().then(
      (license) => current && setAnswer(pick(license)),
      () => current && setAnswer(fallback),
    );
    return () => {
      current = false;
    };
  }, [pick, fallback]);
  return answer;
}
