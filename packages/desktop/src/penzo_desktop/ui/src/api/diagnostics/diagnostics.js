import { request } from '../core/index.js';

export const getDiagnostics = () => request('/api/v1/diagnostics');
