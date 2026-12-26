import { request } from '../core/index.js';

const INSTITUTIONS = '/api/v1/institutions';
const one = (id) => `${INSTITUTIONS}/${encodeURIComponent(id)}`;

export const listInstitutions = () => request(INSTITUTIONS);
export const createInstitution = (details) => request(INSTITUTIONS, 'POST', details);
export const updateInstitution = (id, changes) => request(one(id), 'PATCH', changes);
export const deleteInstitution = (id) => request(one(id), 'DELETE');
export const splitInstitution = (id, choice) => request(`${one(id)}/split`, 'POST', choice);
