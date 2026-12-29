import { useEffect, useState } from 'react';
import { listAddonActions } from '../api/addons/index.js';

/**
 * Says whether licensed add-ons carry out every one of the named Pro actions. Until the list has
 * arrived, or when it cannot be read, nothing is unlocked.
 */
export function useAddonActions() {
  const [names, setNames] = useState([]);
  useEffect(() => {
    let current = true;
    listAddonActions()
      .then(({ items }) => current && setNames(items ?? []))
      .catch(() => {});
    return () => {
      current = false;
    };
  }, []);
  return (...wanted) => wanted.every((name) => names.includes(name));
}
