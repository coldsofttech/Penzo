import { request } from '../core/index.js';

const ACCOUNTS = '/api/v1/accounts';
const one = (id) => `${ACCOUNTS}/${encodeURIComponent(id)}`;

export const listCurrencies = () => request('/api/v1/currencies');
export const listCountries = () => request('/api/v1/countries');
export const getIdentifierRules = () => request(`${ACCOUNTS}/identifier-rules`);
// `everyone` adds the other profiles' accounts, which only the admin may ask for.
export const listAccounts = (everyone = false) =>
  request(`${ACCOUNTS}?include_closed=true${everyone ? '&everyone=true' : ''}`);
export function getBalanceTrend({ date_from, date_to, everyone }) {
  const set = Object.entries({ date_from, date_to, everyone }).filter(([, value]) => value);
  return request(`${ACCOUNTS}/balance-trend?${new URLSearchParams(set)}`);
}
export const listTransferTargets = () => request(`${ACCOUNTS}/transfer-targets`);
export const getAccountRoom = () => request(`${ACCOUNTS}/availability`);
export const createAccount = (details) => request(ACCOUNTS, 'POST', details);
export const updateAccount = (id, changes) => request(one(id), 'PATCH', changes);
export const setAccountCurrencies = (id, currencies) =>
  request(`${one(id)}/currencies`, 'PUT', { currencies });
export const getAccountContents = (id) => request(`${one(id)}/contents`);
export const listStatements = (id) => request(`${one(id)}/statements`);
export const deleteAccount = (id) => request(one(id), 'DELETE');
export const closeAccount = (id) => request(`${one(id)}/close`, 'POST');
export const reopenAccount = (id) => request(`${one(id)}/reopen`, 'POST');
export const countProfileAccounts = (profileId) =>
  request(`/api/v1/profiles/${encodeURIComponent(profileId)}/accounts/count`);
