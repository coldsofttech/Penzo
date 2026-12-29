import { request } from '../core/index.js';

export const getGettingStarted = () => request('/api/v1/getting-started');
export const getTotalCurrencies = () => request('/api/v1/total-currencies');
export const setHiddenTotalCurrencies = (currencies) =>
  request('/api/v1/total-currencies/hidden', 'PUT', { currencies });
