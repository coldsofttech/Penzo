import { getCategoryColumns, setCategoryColumns } from '../api/core/index.js';
import { DEFAULT_COLUMNS } from '../features/categories/columns.js';
import { usePreference } from './usePreference.js';

const CHOICES = [DEFAULT_COLUMNS];

/** The columns the categories table shows, and a function that changes them. */
export const useCategoryColumns = (profile) =>
  usePreference(getCategoryColumns, setCategoryColumns, CHOICES, profile, Array.isArray);
