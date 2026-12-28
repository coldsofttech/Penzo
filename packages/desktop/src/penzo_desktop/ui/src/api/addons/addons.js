import { request } from '../core/api.js';

const ADDONS = '/api/v1/addons';

export const listAddonUis = () => request(`${ADDONS}/ui`);
export const addonFileUrl = (name, path) =>
  `${ADDONS}/${encodeURIComponent(name)}/files/${path.split('/').map(encodeURIComponent).join('/')}`;
