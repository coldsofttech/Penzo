import { TYPE_ICONS } from '../../shared/accountIcons.js';
import { merchantTypeIcon } from '../../shared/merchantIcons.js';

/** Gives each row the icons of its merchant, category and account. */
export function rowIcons({ savedMerchants, merchantTypes, categories, accounts }) {
  const merchants = new Map(
    savedMerchants.map((each) => [
      each.name.toLowerCase(),
      merchantTypeIcon(merchantTypes, each.type),
    ]),
  );
  const category = new Map(categories.map((each) => [each.id, each.icon]));
  const account = new Map(accounts.map((each) => [each.id, TYPE_ICONS.get(each.type)]));
  return (row) => ({
    // A merchant that is not saved shows which way the money went.
    merchant:
      merchants.get(row.merchant?.toLowerCase()) ??
      (row.amount_minor > 0 ? 'arrow-down-left' : 'arrow-up-right'),
    category: category.get(row.category_id) ?? 'tag',
    account: account.get(row.account_id) ?? 'folder',
  });
}
