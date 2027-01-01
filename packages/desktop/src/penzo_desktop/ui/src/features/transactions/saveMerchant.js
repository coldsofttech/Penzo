import { merchantsApi } from '../../api/categories/index.js';

/**
 * Keeps a shop typed on a transaction as a merchant, under the transaction's category. A member's
 * merchant is theirs alone until the admin approves it. Nothing to do if it is already saved,
 * unchanged, or there is no category to give it.
 */
export async function saveMerchant(merchants, before, saved) {
  const name = saved?.merchant;
  if (!name || !saved.category_id || name === before?.merchant) return;
  const sought = name.toLowerCase();
  if (merchants.some((each) => each.name.toLowerCase() === sought)) return;
  await merchantsApi.create({ name, category_id: saved.category_id });
}
