import { TYPE_ICONS } from '../../shared/accountIcons.js';
import { ACCOUNT_TYPES } from '../accounts/types.js';

const TYPE_LABELS = new Map(ACCOUNT_TYPES.map(({ value, label }) => [value, label]));
const TOP = new Map([
  ['top3', 3],
  ['top5', 5],
]);

// Cash needs no bank; the null character keeps this apart from any bank's name.
const CASH = '\0cash';

// The ways accounts can be added up into rows that open.
const GROUPS = new Map([
  [
    'type',
    {
      of: (account) => account.type,
      name: (type) => TYPE_LABELS.get(type) ?? type,
      icon: (type) => TYPE_ICONS.get(type) ?? 'folder',
    },
  ],
  [
    'bank',
    {
      of: (account) => account.institution || (account.type === 'cash' ? CASH : ''),
      name: (key) => (key === CASH ? TYPE_LABELS.get('cash') : key || 'No bank or company'),
      icon: (key) => (key === CASH ? TYPE_ICONS.get('cash') : 'bank'),
    },
  ],
]);

const sum = (accounts) => accounts.reduce((total, each) => total + each.balance_minor, 0);
const largestFirst = (a, b) => b.minor - a.minor;

const accountRow = (account) => ({
  id: account.id,
  name: account.name,
  icon: TYPE_ICONS.get(account.type) ?? 'folder',
  minor: account.balance_minor,
});

function rowsFor(accounts, show) {
  if (show === 'total') return [];
  const by = GROUPS.get(show);
  if (!by) return accounts.map(accountRow).sort(largestFirst).slice(0, TOP.get(show));
  return [...new Set(accounts.map(by.of))]
    .map((group) => ({
      group,
      id: group,
      name: by.name(group),
      icon: by.icon(group),
      minor: sum(accounts.filter((each) => by.of(each) === group)),
    }))
    .sort(largestFirst);
}

/** Open accounts that the settings leave in, with or without a balance. */
export const chosenAccounts = (accounts, { excluded }) =>
  accounts.filter((each) => !each.closed_at && !excluded.includes(each.id));

/**
 * A total and its rows for each currency, never adding currencies together.
 * With a `group`, the rows are the accounts of that type, bank or company.
 */
export function summarise(accounts, settings, group) {
  const opened = group === undefined ? undefined : GROUPS.get(settings.show);
  const chosen = chosenAccounts(accounts, settings);
  const known = chosen.filter(
    (each) => each.balance_minor !== null && (!opened || opened.of(each) === group),
  );
  const codes = [...new Set(known.map((each) => each.currency))].sort();
  const shown = codes.includes(settings.currency) ? [settings.currency] : codes;
  return {
    currencies: codes,
    missing: chosen.filter((each) => each.balance_minor === null).length,
    groups: shown.map((currency) => {
      const held = known.filter((each) => each.currency === currency);
      return {
        currency,
        total: sum(held),
        rows: rowsFor(held, opened ? 'all' : settings.show),
      };
    }),
  };
}
