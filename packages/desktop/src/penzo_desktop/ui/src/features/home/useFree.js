import { useLicense } from './useLicense.js';

// A trial lifts the limits too, so only no license at all is Free.
const isFree = (license) => !license.active;

/** Whether the plan is Free: null until known, so Free-only things wait for it. */
export const useFree = () => useLicense(isFree, false);
