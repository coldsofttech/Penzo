import { runAddonAction } from '../addons/index.js';
import { request } from '../core/index.js';

const TRANSACTIONS = '/api/v1/transactions';
const one = (id) => `${TRANSACTIONS}/${encodeURIComponent(id)}`;

/** `query` holds the filters, page and sort; empty values are left out. */
export function listTransactions(query) {
  const set = Object.entries(query).filter(([, value]) => value !== '' && value !== false);
  return request(`${TRANSACTIONS}?${new URLSearchParams(set)}`);
}
export const listTransactionMerchants = (everyone = false) =>
  request(`${TRANSACTIONS}/merchants${everyone ? '?everyone=true' : ''}`);
export function getSpending({ date_from, date_to, category_id, merchant, everyone }) {
  const set = Object.entries({ date_from, date_to, category_id, merchant, everyone }).filter(
    // An empty merchant asks for the money that names none.
    ([key, value]) => value || (key === 'merchant' && value === ''),
  );
  return request(`${TRANSACTIONS}/spending?${new URLSearchParams(set)}`);
}
export function getMerchantSpending({ date_from, date_to, everyone }) {
  const set = Object.entries({ date_from, date_to, everyone }).filter(([, value]) => value);
  return request(`${TRANSACTIONS}/spending/merchants?${new URLSearchParams(set)}`);
}
export function getMoney(query) {
  const set = Object.entries(query).filter(([, value]) => value);
  return request(`${TRANSACTIONS}/money?${new URLSearchParams(set)}`);
}
export function getTransfers(query) {
  const set = Object.entries(query).filter(([, value]) => value);
  return request(`${TRANSACTIONS}/transfers?${new URLSearchParams(set)}`);
}
export const getTransaction = (id) => request(one(id));
export const addTransaction = (details) => request(TRANSACTIONS, 'POST', details);
export const updateTransaction = (id, changes) => request(one(id), 'PATCH', changes);
export const deleteTransaction = (id) => request(one(id), 'DELETE');
export const getImport = (id) => request(`${one(id)}/import`);
/** Gives the transactions a category, a merchant or both; what is left out stays. */
export const changeTransactions = (ids, { categoryId, merchant }) =>
  runAddonAction('transactions.set-category', {
    ids,
    category_id: categoryId || undefined,
    merchant: merchant || undefined,
  });
