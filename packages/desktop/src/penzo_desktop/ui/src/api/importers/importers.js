import { request } from '../core/index.js';
import { runJob } from './jobs.js';

const IMPORTERS = '/api/v1/importers';

export const suggestAccount = (content) => request(`${IMPORTERS}/suggest`, 'POST', { content });
export const readStatement = (details, options) => runJob('read', details, options);
export const saveStatement = (details, options) => runJob('commit', details, options);
export const importOptions = () => request(`${IMPORTERS}/options`);
export const checkBalances = (details) => request(`${IMPORTERS}/balance-check`, 'POST', details);
export const listFormats = (accountId) =>
  request(`${IMPORTERS}/formats?account_id=${encodeURIComponent(accountId)}`);
export const saveFormat = (details) => request(`${IMPORTERS}/formats`, 'POST', details);
export const deleteFormat = (id) => request(`${IMPORTERS}/formats/${id}`, 'DELETE');
export const listAllFormats = () => request(`${IMPORTERS}/formats/all`);
export const renameFormat = (id, name) => request(`${IMPORTERS}/formats/${id}`, 'PATCH', { name });

const passwordOf = (accountId) => `${IMPORTERS}/passwords/${encodeURIComponent(accountId)}`;
export const hasPassword = (accountId) => request(passwordOf(accountId));
export const forgetPassword = (accountId) => request(passwordOf(accountId), 'DELETE');
