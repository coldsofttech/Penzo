import { request } from '../core/index.js';

const EXPORTS = '/api/v1/exports';

export const exportTransactionsCsv = (wanted) => request(`${EXPORTS}/transactions`, 'POST', wanted);
export const exportFamily = (format) =>
  request(`${EXPORTS}/family?file_format=${encodeURIComponent(format)}`, 'POST');
