import { request } from '../core/index.js';

/** The three lists share their routes: add, change, remove and review. */
const list = (path, changeMethod = 'PATCH') => {
  const url = `/api/v1/${path}`;
  const one = (id) => `${url}/${encodeURIComponent(id)}`;
  return {
    list: () => request(url),
    create: (details) => request(url, 'POST', details),
    update: (id, details) => request(one(id), changeMethod, details),
    remove: (id) => request(one(id), 'DELETE'),
    pending: () => request(`${url}/pending`),
    approve: (id) => request(`${one(id)}/approve`, 'POST'),
    dismiss: (id) => request(`${one(id)}/dismiss`, 'POST'),
    merge: (id, into) => request(`${one(id)}/merge`, 'POST', { into }),
  };
};

export const categoriesApi = list('categories');
export const merchantsApi = list('merchants');
export const getMerchantTypes = () => request('/api/v1/merchant-types');
export const rulesApi = list('category-rules', 'PUT');
export const getIcons = () => request('/api/v1/icons');
export const getCategoryPlan = () => request('/api/v1/categories/plan');
export const getMerchantPlan = () => request('/api/v1/merchants/plan');
