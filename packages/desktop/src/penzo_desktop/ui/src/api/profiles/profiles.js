import { request } from '../core/index.js';

const PROFILES = '/api/v1/profiles';
const one = (id) => `${PROFILES}/${encodeURIComponent(id)}`;

export const listAvatars = () => request('/api/v1/avatars');
export const listProfiles = () => request(`${PROFILES}?include_archived=true`);
export const getProfileRoom = () => request(`${PROFILES}/availability`);
export const listDueForAdulthood = () => request(`${PROFILES}/due-for-adulthood`);
export const createProfile = (details) => request(PROFILES, 'POST', details);
export const updateProfile = (id, changes) => request(one(id), 'PATCH', changes);
export const resetPassword = (id) => request(`${one(id)}/reset-password`, 'POST');
export const removeProfile = (id) => request(one(id), 'DELETE');
export const archiveProfile = (id) => request(`${one(id)}/archive`, 'POST');
export const unarchiveProfile = (id) => request(`${one(id)}/unarchive`, 'POST');
export const convertToAdult = (id) => request(`${one(id)}/convert-to-adult`, 'POST');
