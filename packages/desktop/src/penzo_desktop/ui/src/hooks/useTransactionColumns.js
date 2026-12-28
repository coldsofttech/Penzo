import { getTransactionColumns, setTransactionColumns } from '../api/core/index.js';
import { DEFAULT_COLUMNS } from '../features/transactions/columns.js';
import { usePreference } from './usePreference.js';

const CHOICES = [DEFAULT_COLUMNS];

/** The columns the transactions table shows, and a function that changes them. */
export const useTransactionColumns = (profile) =>
  usePreference(getTransactionColumns, setTransactionColumns, CHOICES, profile, Array.isArray);
