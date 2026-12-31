import { request } from '../core/api.js';

const ADDONS = '/api/v1/addons';

export const listAddonActions = () => request(`${ADDONS}/actions`);
/** The server needs a body on every action, so one that takes no arguments sends `{}`. */
export const runAddonAction = (name, body = {}) =>
  request(`${ADDONS}/actions/${encodeURIComponent(name)}`, 'POST', body);
export const listAddonUis = () => request(`${ADDONS}/ui`);
export const addonFileUrl = (name, path) =>
  `${ADDONS}/${encodeURIComponent(name)}/files/${path.split('/').map(encodeURIComponent).join('/')}`;
