import { getAccountsView, setAccountsView } from '../api/core/index.js';
import { usePreference } from './usePreference.js';

const CHOICES = ['rows', 'cards'];

/** How the accounts are listed, and a function that changes it. */
export const useAccountsView = (profile) =>
  usePreference(getAccountsView, setAccountsView, CHOICES, profile);
