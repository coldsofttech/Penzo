import { useLicense } from './useLicense.js';

const isPro = (license) => Boolean(license.active) && license.type === 'pro';

/** Whether the plan is Pro: null until known. */
export const usePro = () => useLicense(isPro, false);
