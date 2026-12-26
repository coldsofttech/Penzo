import { request, setToken } from './core.js';

const FAMILIES = '/api/v1/families';
const SESSION = '/api/v1/session';

export const listFamilies = () => request(FAMILIES);

export const createFamily = (name, password) => request(FAMILIES, 'POST', { name, password });

export async function unlockFamily(name, password) {
  const { token, ...session } = await request(`${FAMILIES}/unlock`, 'POST', { name, password });
  setToken(token);
  return session;
}

export async function lockFamily() {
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

export const makePrimary = () => request(`${SESSION}/primary`, 'POST');
