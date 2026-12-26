import { request } from '../core/index.js';

const NOTIFICATIONS = '/api/v1/notifications';

export const listNotifications = () => request(NOTIFICATIONS);
export const markNotificationRead = (id) =>
  request(`${NOTIFICATIONS}/${encodeURIComponent(id)}/read`, 'POST');
export const markAllNotificationsRead = () => request(`${NOTIFICATIONS}/read`, 'POST');
