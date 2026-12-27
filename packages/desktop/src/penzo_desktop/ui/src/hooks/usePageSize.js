import { getPageSize, setPageSize } from '../api/core/index.js';
import { PAGE_SIZES } from '../shared/pageSizes.js';
import { usePreference } from './usePreference.js';

/** How many entries the profile's lists show on a page, and a function that changes it. */
export const usePageSize = (profile) =>
  usePreference(getPageSize, setPageSize, PAGE_SIZES, profile);
