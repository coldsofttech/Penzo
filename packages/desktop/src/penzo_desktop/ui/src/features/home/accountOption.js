import { TYPE_ICONS } from '../../shared/accountIcons.js';

/** An account as a widget's settings list it, with its type's icon. */
export const accountOption = (account) => ({
  value: account.id,
  label: `${account.name} (${account.owner ?? account.currency})`,
  icon: TYPE_ICONS.get(account.type) ?? 'folder',
});
