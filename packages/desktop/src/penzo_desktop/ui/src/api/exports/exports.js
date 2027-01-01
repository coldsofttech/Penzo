import { request } from '../core/index.js';

const EXPORTS = '/api/v1/exports';

export const exportTransactionsCsv = (wanted) => request(`${EXPORTS}/transactions`, 'POST', wanted);
export const exportFamily = (format) =>
  request(`${EXPORTS}/family?file_format=${encodeURIComponent(format)}`, 'POST');

export const startExport = (kind, options) => request(`${EXPORTS}/jobs`, 'POST', { kind, options });
export const getExport = (id) => request(`${EXPORTS}/jobs/${encodeURIComponent(id)}`);
export const exportProfile = (format) =>
  request(`${EXPORTS}/profile?file_format=${encodeURIComponent(format)}`, 'POST');
