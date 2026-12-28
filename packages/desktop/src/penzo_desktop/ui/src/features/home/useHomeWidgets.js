import { getHomeWidgets, setHomeWidgets } from '../../api/core/index.js';
import { usePreference } from '../../hooks/usePreference.js';

const NONE = [{}];
const isMap = (saved) => Boolean(saved) && typeof saved === 'object';

/** What the profile chose for its home page, and how to change it. */
export function useHomeWidgets(profile) {
  const [saved, save] = usePreference(getHomeWidgets, setHomeWidgets, NONE, profile, isMap);
  const change = (id, changes) => save({ ...saved, [id]: { ...saved[id], ...changes } });
  return { saved, change, replace: save };
}
