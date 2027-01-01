import { useEffect, useState } from 'react';
import { listGuides } from '../../../api/guides/index.js';

/** The user guide's topics. `failed` is set when they cannot be read. */
export function useGuides() {
  const [state, setState] = useState({ topics: [], failed: false, loading: true });
  useEffect(() => {
    let current = true;
    listGuides().then(
      ({ items }) => current && setState({ topics: items, failed: false, loading: false }),
      () => current && setState({ topics: [], failed: true, loading: false }),
    );
    return () => {
      current = false;
    };
  }, []);
  return state;
}
