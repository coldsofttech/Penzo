import { getMerchantColumns, setMerchantColumns } from '../api/core/index.js';
import { DEFAULT_COLUMNS } from '../features/categories/merchantList.js';
import { usePreference } from './usePreference.js';

const CHOICES = [DEFAULT_COLUMNS];

/** The columns the merchants table shows, and a function that changes them. */
export const useMerchantColumns = (profile) =>
  usePreference(getMerchantColumns, setMerchantColumns, CHOICES, profile, Array.isArray);
