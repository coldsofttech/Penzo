import { runAddonAction } from '../addons/index.js';
import { request } from '../core/index.js';

const INSTITUTIONS = '/api/v1/institutions';
const one = (id) => `${INSTITUTIONS}/${encodeURIComponent(id)}`;

export const listInstitutions = () => request(INSTITUTIONS);
export const getInstitutionPlan = () => request(`${INSTITUTIONS}/plan`);
export const createInstitution = (details) => request(INSTITUTIONS, 'POST', details);
export const updateInstitution = (id, changes) => request(one(id), 'PATCH', changes);
export const deleteInstitution = (id) => request(one(id), 'DELETE');

const PENDING = `${INSTITUTIONS}/pending`;

export const listPending = () => request(PENDING);
export const approvePending = (details) => request(`${PENDING}/approve`, 'POST', details);
const bulk = (action, body) => runAddonAction(`institutions.bulk-${action}`, body);
export const approveManyPending = (names, kind) => bulk('approve', { names, kind });
export const mergeManyPending = (names, into) => bulk('merge', { names, into });
export const dismissManyPending = (names) => bulk('dismiss', { names });
export const mergePending = (pending, into) =>
  request(`${PENDING}/merge`, 'POST', { pending, into });
export const dismissPending = (pending) => request(`${PENDING}/dismiss`, 'POST', { pending });
