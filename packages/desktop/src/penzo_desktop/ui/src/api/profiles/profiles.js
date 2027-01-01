import { request } from '../core/index.js';

const PROFILES = '/api/v1/profiles';
const one = (id) => `${PROFILES}/${encodeURIComponent(id)}`;

export const listAvatars = () => request('/api/v1/avatars');
export const listPremiumAvatars = () => request('/api/v1/avatars/pro');
export const listLockedAvatars = () => request('/api/v1/avatars/locked');
export const listProfiles = () => request(`${PROFILES}?include_archived=true`);
export const getProfileRoom = () => request(`${PROFILES}/availability`);
export const listDueForAdulthood = () => request(`${PROFILES}/due-for-adulthood`);
export const createProfile = (details) => request(PROFILES, 'POST', details);
let changed = () => {};
/** Call `listener` after a profile is saved. Returns a function that stops it. */
export const setProfileChangedListener = (listener) => {
  changed = listener;
  return () => {
    changed = () => {};
  };
};
export const updateProfile = async (id, changes) => {
  const saved = await request(one(id), 'PATCH', changes);
  changed();
  return saved;
};
export const resetPassword = (id) => request(`${one(id)}/reset-password`, 'POST');
/** `accounts` says what happens to the profile's accounts, as query parameters. */
export const removeProfile = (id, accounts) =>
  request(accounts ? `${one(id)}?${new URLSearchParams(accounts)}` : one(id), 'DELETE');
/** `password` is needed when archiving your own profile. */
export const archiveProfile = (id, password) =>
  request(`${one(id)}/archive`, 'POST', password && { password });
export const unarchiveProfile = (id) => request(`${one(id)}/unarchive`, 'POST');
export const convertToAdult = (id) => request(`${one(id)}/convert-to-adult`, 'POST');
