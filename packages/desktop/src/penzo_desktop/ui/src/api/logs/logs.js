import { request } from '../core/index.js';

const LOG_SETTINGS = '/api/v1/log-settings';

export const getLogSettings = () => request(LOG_SETTINGS);
export const setLogSettings = (settings) => request(LOG_SETTINGS, 'PUT', settings);
