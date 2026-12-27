import { getAccountsScope, setAccountsScope } from '../api/core/index.js';
import { usePreference } from './usePreference.js';

const CHOICES = ['own', 'all'];

/** Whose accounts the admin lists, `own` or `all`, and a function that changes it. */
export const useAccountsScope = (profile) =>
  usePreference(getAccountsScope, setAccountsScope, CHOICES, profile);
