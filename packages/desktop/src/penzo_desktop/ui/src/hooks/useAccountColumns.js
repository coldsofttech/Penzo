import { getAccountColumns, setAccountColumns } from '../api/core/index.js';
import { DEFAULT_COLUMNS } from '../features/accounts/columns.js';
import { usePreference } from './usePreference.js';

const CHOICES = [DEFAULT_COLUMNS];

/** The columns the accounts table shows, and a function that changes them. */
export const useAccountColumns = (profile) =>
  usePreference(getAccountColumns, setAccountColumns, CHOICES, profile, Array.isArray);
