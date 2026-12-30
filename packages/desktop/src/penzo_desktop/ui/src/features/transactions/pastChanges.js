import { runAddonAction } from '../../api/addons/index.js';

/** How many earlier transactions the choice just learned would change. None without Pro. */
export async function countPast(id) {
  try {
    const found = await runAddonAction('category-rules.past', { transaction_id: id });
    return found?.changes ?? 0;
  } catch {
    return 0;
  }
}

export const updatePast = (id) =>
  runAddonAction('category-rules.apply-past', { transaction_id: id });
