import { getHomeWidgets, setHomeWidgets } from '../../api/core/index.js';
import { usePreference } from '../../hooks/usePreference.js';
import { keptLayout, shownLayout } from './newWidgets.js';

const NONE = [{}];
const isMap = (saved) => Boolean(saved) && typeof saved === 'object';

/** What the profile chose for its home page on this plan, and how to change it. */
export function useHomeWidgets(profile, free, admin) {
  const [stored, save] = usePreference(getHomeWidgets, setHomeWidgets, NONE, profile, isMap);
  const saved = shownLayout(stored, free, admin);
  const replace = (next) => save(keptLayout(stored, next, free, admin));
  const change = (id, changes) => replace({ ...saved, [id]: { ...saved[id], ...changes } });
  return { saved, change, replace };
}
