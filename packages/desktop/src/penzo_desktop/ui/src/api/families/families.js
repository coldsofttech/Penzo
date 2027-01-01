import { request, setToken } from '../core/index.js';

const FAMILIES = '/api/v1/families';
const SESSION = '/api/v1/session';

export const listFamilies = () => request(FAMILIES);

export const getFamilyRoom = () => request(`${FAMILIES}/availability`);

export const listSignInProfiles = (familyId) =>
  request(`${FAMILIES}/${encodeURIComponent(familyId)}/profiles`);

export const createFamily = ({ name, adminName, born, password }) =>
  request(FAMILIES, 'POST', { name, admin_name: adminName, date_of_birth: born, password });

export async function loginFamily(name, profileId, password) {
  const body = { name, profile_id: profileId, password };
  const { token, ...session } = await request(`${FAMILIES}/login`, 'POST', body);
  setToken(token);
  return session;
}

export async function logoutFamily() {
  try {
    await request(SESSION, 'DELETE');
  } finally {
    setToken(null);
  }
}

export const recoverFamily = (name, recoveryKey, newPassword) =>
  request(`${FAMILIES}/recover`, 'POST', {
    name,
    recovery_key: recoveryKey,
    new_password: newPassword,
  });

export const checkRecoveryKey = async (name, recoveryKey) => {
  const body = { name, recovery_key: recoveryKey };
  return (await request(`${FAMILIES}/recovery-key/check`, 'POST', body)).valid;
};

export const getSession = () => request(SESSION);

export const changePassword = (currentPassword, newPassword) =>
  request(`${SESSION}/password`, 'POST', {
    current_password: currentPassword,
    new_password: newPassword,
  });

export const newRecoveryKey = async (password) =>
  (await request(`${SESSION}/recovery-key`, 'POST', { password })).recovery_key;

export const setFamilyTaxRegion = (region) =>
  request(`${SESSION}/tax-region`, 'PUT', { tax_region: region });

export const setFamilyMainCurrency = (currency) =>
  request(`${SESSION}/main-currency`, 'PUT', { main_currency: currency });

export const setFamilyMonthStartDay = (day) =>
  request(`${SESSION}/month-start-day`, 'PUT', { month_start_day: day });

export const setFamilyWeekStartDay = (day) =>
  request(`${SESSION}/week-start-day`, 'PUT', { week_start_day: day });

export const setFamilyTransfers = (enabled) =>
  request(`${SESSION}/family-transfers`, 'PUT', { enabled });

export const makePrimary = () => request(`${SESSION}/primary`, 'POST');

export const listBlockingProfiles = () => request(`${SESSION}/family/blocking-profiles`);

export const deleteFamily = (password) => request(`${SESSION}/family/delete`, 'POST', { password });
