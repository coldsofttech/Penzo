import { TYPE_ICONS } from '../../shared/accountIcons.js';
import { merchantChoices } from './merchantChoices.js';

const ACCOUNT = 'account:';
const NAME = 'name:';

const account = (group) => (each) => ({
  value: `${ACCOUNT}${each.id}`,
  label: `${each.name} (${each.currency})${each.owner_name ? ` · ${each.owner_name}` : ''}`,
  icon: TYPE_ICONS.get(each.type) ?? 'folder',
  group,
});

/** Everywhere money can go: your accounts, the family's, then people and places by name. */
export function transferChoices(accounts, merchants, types, merchant) {
  // Without the first entry, which is "Auto-detect": a transfer says where it went.
  const names = merchantChoices(merchants, types, null, merchant).slice(1);
  return [
    ...accounts.filter((each) => !each.owner_name).map(account('My accounts')),
    ...accounts.filter((each) => each.owner_name).map(account('Family')),
    ...names.map((each) => ({
      ...each,
      value: `${NAME}${each.value}`,
      group: 'Someone or somewhere else',
    })),
  ];
}

export const choiceValue = (other, merchant) => {
  if (other) return `${ACCOUNT}${other.id}`;
  return merchant ? `${NAME}${merchant}` : '';
};

/** What a choice sets. Anything that is not an option's value is a name that was typed. */
export function choiceDetails(value) {
  if (value.startsWith(ACCOUNT)) {
    return { transfer_account_id: value.slice(ACCOUNT.length), merchant: '' };
  }
  const name = value.startsWith(NAME) ? value.slice(NAME.length) : value;
  return { transfer_account_id: '', merchant: name.slice(0, 60) };
}
