import { request } from '../core/index.js';

export const getGettingStarted = () => request('/api/v1/getting-started');
