import { useEffect, useState } from 'react';
import { getLicense } from '../../api/license/index.js';

/** Whether the plan is Pro: null until known. */
export function usePro() {
  const [pro, setPro] = useState(null);
  useEffect(() => {
    let current = true;
    getLicense().then(
      (license) => current && setPro(Boolean(license.active) && license.type === 'pro'),
      () => current && setPro(false),
    );
    return () => {
      current = false;
    };
  }, []);
  return pro;
}
