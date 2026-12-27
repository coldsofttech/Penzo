import { countryOptions } from '../../shared/countries.js';

export const NO_FILTERS = {
  search: '',
  type: '',
  status: '',
  institution: '',
  country: '',
  currency: '',
  // The owners' profile ids, for the admin. None chosen means everyone.
  profile_id: [],
};

/** The values the accounts use for one field, without repeats. */
const used = (accounts, field) =>
  [...new Set(accounts.map((account) => Reflect.get(account, field)).filter(Boolean))].sort(
    (a, b) => a.localeCompare(b),
  );

const plain = (values) => values.map((value) => ({ value, label: value }));

/** The profiles that own accounts, always offering `me` so the default choice holds. */
const owners = (accounts, me) =>
  [...new Map([[me.id, me.name], ...accounts.map((each) => [each.profile_id, each.owner])])]
    .map(([value, label]) => ({ value, label }))
    .sort((a, b) => a.label.localeCompare(b.label));

/** What the institution, country, currency and, for the admin `me`, user name filters offer. */
export const filterChoices = (accounts, me) => ({
  ...(me && { profile_id: owners(accounts, me) }),
  institution: plain(used(accounts, 'institution')),
  country: countryOptions(used(accounts, 'country')),
  currency: plain(used(accounts, 'currency')),
});

/** The filters, dropping any choice that no account has any more. */
export function usableFilters(filters, choices) {
  const kept = Object.entries(choices).map(([name, options]) => {
    const value = Reflect.get(filters, name);
    const offered = (one) => options.some((option) => option.value === one);
    if (Array.isArray(value)) return [name, value.filter(offered)];
    return [name, offered(value) ? value : ''];
  });
  return { ...filters, ...Object.fromEntries(kept) };
}

/** Whether an account's owner is among the chosen ones. */
export const ownedBy = (account, chosen) => !chosen.length || chosen.includes(account.profile_id);

/** The accounts that pass every filter. Search never looks at account numbers. */
export function filterAccounts(accounts, filters) {
  const { search, status, profile_id: chosenOwners = [], ...exact } = filters;
  const wanted = search.trim().toLocaleLowerCase();
  const chosen = Object.entries(exact).filter(([, value]) => value);
  return accounts.filter(
    (account) =>
      ownedBy(account, chosenOwners) &&
      chosen.every(([field, value]) => Reflect.get(account, field) === value) &&
      (!status || Boolean(account.closed_at) === (status === 'closed')) &&
      (!wanted ||
        [account.name, account.institution].some((text) =>
          text?.toLocaleLowerCase().includes(wanted),
        )),
  );
}
