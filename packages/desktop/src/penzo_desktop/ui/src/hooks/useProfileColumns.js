import { getProfileColumns, setProfileColumns } from '../api/core/index.js';
import { DEFAULT_COLUMNS } from '../features/profiles/columns.js';
import { usePreference } from './usePreference.js';

const CHOICES = [DEFAULT_COLUMNS];

/** The columns the profiles table shows, and a function that changes them. */
export const useProfileColumns = (profile) =>
  usePreference(getProfileColumns, setProfileColumns, CHOICES, profile, Array.isArray);
