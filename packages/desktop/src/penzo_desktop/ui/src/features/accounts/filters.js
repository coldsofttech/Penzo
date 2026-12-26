import { countryOptions } from '../../shared/countries.js';

export const NO_FILTERS = {
  search: '',
  type: '',
  status: '',
  institution: '',
  country: '',
  currency: '',
};

/** The values the accounts use for one field, without repeats. */
const used = (accounts, field) =>
  [...new Set(accounts.map((account) => Reflect.get(account, field)).filter(Boolean))].sort(
    (a, b) => a.localeCompare(b),
  );

const plain = (values) => values.map((value) => ({ value, label: value }));

/** What the institution, country and currency filters offer. */
export const filterChoices = (accounts) => ({
  institution: plain(used(accounts, 'institution')),
  country: countryOptions(used(accounts, 'country')),
  currency: plain(used(accounts, 'currency')),
});

/** The filters, dropping any choice that no account has any more. */
export function usableFilters(filters, choices) {
  const kept = Object.entries(choices).map(([name, options]) => {
    const value = Reflect.get(filters, name);
    return [name, options.some((option) => option.value === value) ? value : ''];
  });
  return { ...filters, ...Object.fromEntries(kept) };
}

export const isFiltered = (filters) => Object.values(filters).some((value) => value.trim());

/** The accounts that pass every filter. Search never looks at account numbers. */
export function filterAccounts(accounts, filters) {
  const { search, status, ...exact } = filters;
  const wanted = search.trim().toLocaleLowerCase();
  const chosen = Object.entries(exact).filter(([, value]) => value);
  return accounts.filter(
    (account) =>
      chosen.every(([field, value]) => Reflect.get(account, field) === value) &&
      (!status || Boolean(account.closed_at) === (status === 'closed')) &&
      (!wanted ||
        [account.name, account.institution].some((text) =>
          text?.toLocaleLowerCase().includes(wanted),
        )),
  );
}
