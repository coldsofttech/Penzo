import { useEffect, useState } from 'react';
import { loadAddon } from './loadAddons.js';

/** The add-on filling `slot`: undefined while it is looked for, null when there is none. */
export function useAddon(slot) {
  const [addon, setAddon] = useState(undefined);
  useEffect(() => {
    let current = true;
    loadAddon(slot).then((found) => current && setAddon(found));
    return () => {
      current = false;
    };
  }, [slot]);
  return addon;
}
