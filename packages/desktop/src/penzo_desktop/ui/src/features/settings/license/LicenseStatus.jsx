import { show } from '../../../shared/components/DateField/dates.js';
import { daysText } from '../../license/noticeText.js';
import { PLAN_NAMES } from './plans.js';

/** What the installed licence is worth: its type and expiry. */
export default function LicenseStatus({ license }) {
  const { type, active, expires, detail, status, days_left: days } = license;
  const until = expires && show(expires.slice(0, 10));
  return (
    <>
      {!type && <p>No license installed. You are on the Free plan.</p>}
      {type && active && (
        <p>
          {PLAN_NAMES[type]} license active{until ? `, until ${until}` : ''}
          {days == null ? '' : ` (${daysText(days)} left)`}.
        </p>
      )}
      {type && !active && (
        <p>
          {PLAN_NAMES[type]} license not active: {detail || String(status).replaceAll('_', ' ')}.
        </p>
      )}
    </>
  );
}
