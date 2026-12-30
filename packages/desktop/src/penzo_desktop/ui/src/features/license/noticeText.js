import { PLAN_NAMES } from '../settings/license/plans.js';

export const daysText = (days) => (days === 1 ? '1 day' : `${days} days`);

/** What the expiry banner says about the licence. */
export function noticeText({ type, status, days_left: days }) {
  const licence = `Your ${PLAN_NAMES[type]} license`;
  if (status === 'expired') return `${licence} has expired.`;
  if (days === 0) return `${licence} expires today.`;
  return `${licence} expires in ${daysText(days)}.`;
}
