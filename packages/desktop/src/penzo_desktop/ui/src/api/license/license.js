import { request } from '../core/index.js';

const LICENSE = '/api/v1/license';

export const getLicense = () => request(LICENSE);
export const getPlans = () => request(`${LICENSE}/plans`);
export const setLicense = (key) => request(LICENSE, 'PUT', { key });
export const removeLicense = () => request(LICENSE, 'DELETE');
export const requestLicense = (type) => request(`${LICENSE}/request`, 'POST', { type });
export const dismissLicenseNotice = () => request(`${LICENSE}/notice/dismiss`, 'POST');
export const getPlanUsage = () => request(`${LICENSE}/usage`);
