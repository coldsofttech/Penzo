import { categoriesApi, merchantsApi, rulesApi } from '../../api/categories/index.js';
import { mergeChoices } from './mergeChoices.js';

// In the order they are approved: a merchant or rule needs its category approved first.
const APIS = { category: categoriesApi, merchant: merchantsApi, rule: rulesApi };

export const pendingKey = (entry) => `${entry.kind}-${entry.id}`;

const PATHS = { category: 'categories', merchant: 'merchants', rule: 'category-rules' };

/** Whether reviewing all of `picked` at once still needs Pro. */
export const isLocked = (picked, unlocked) =>
  !picked.every((each) => unlocked(`${PATHS[each.kind]}.bulk-approve`));

/** What all of `picked` can be merged into, or null when they are not all one mergeable kind. */
export function sharedChoices(picked, lists) {
  const kind = picked[0]?.kind;
  if (!kind || kind === 'rule' || picked.some((each) => each.kind !== kind)) return null;
  return mergeChoices(picked[0], lists);
}

/** Do `action` for every picked entry, one request per kind. Resolves to those refused. */
export async function bulkReview(action, picked, into) {
  const refused = [];
  for (const [kind, api] of Object.entries(APIS)) {
    const group = picked.filter((each) => each.kind === kind);
    if (!group.length) continue;
    const ids = group.map((each) => each.id);
    const { failed } = await api[action](ids, into);
    for (const { item, message } of failed) {
      const entry = group.find((each) => each.id === item);
      refused.push({ key: pendingKey(entry), name: entry.name, message });
    }
  }
  return refused;
}
