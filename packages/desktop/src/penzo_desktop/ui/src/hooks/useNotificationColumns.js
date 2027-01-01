import { getNotificationColumns, setNotificationColumns } from '../api/core/index.js';
import { DEFAULT_COLUMNS } from '../features/notifications/columns.js';
import { usePreference } from './usePreference.js';

const CHOICES = [DEFAULT_COLUMNS];

/** The columns the notifications table shows, and a function that changes them. */
export const useNotificationColumns = (profile) =>
  usePreference(getNotificationColumns, setNotificationColumns, CHOICES, profile, Array.isArray);
