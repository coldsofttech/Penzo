import { getInstitutionColumns, setInstitutionColumns } from '../api/core/index.js';
import { DEFAULT_COLUMNS } from '../features/institutions/columns.js';
import { usePreference } from './usePreference.js';

const CHOICES = [DEFAULT_COLUMNS];

/** The columns the banks and companies table shows, and a function that changes them. */
export const useInstitutionColumns = (profile) =>
  usePreference(getInstitutionColumns, setInstitutionColumns, CHOICES, profile, Array.isArray);
