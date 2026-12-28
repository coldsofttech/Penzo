import { useEffect, useState } from 'react';
import { getLicense } from '../../../api/license/index.js';

/** What the menu calls the plans page, read each time `open` turns on. Empty until known. */
export default function usePlanLabel(open) {
  const [label, setLabel] = useState('');

  useEffect(() => {
    if (!open) return undefined;
    let current = true;
    const show = (pro) => current && setLabel(pro ? 'Plans & features' : 'Upgrade to Pro');
    getLicense().then(
      (license) => show(license.active && license.type === 'pro'),
      () => show(true),
    );
    return () => {
      current = false;
    };
  }, [open]);

  return label;
}
