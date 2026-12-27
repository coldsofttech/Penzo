import { PLAN_NAMES } from './plans.js';

/** What the installed licence is worth: its type and expiry. */
export default function LicenseStatus({ license }) {
  const { type, active, expires, detail, status } = license;
  const until = expires && new Date(expires).toLocaleDateString();
  return (
    <>
      {!type && <p>No license installed. You are on the Free plan.</p>}
      {type && active && (
        <p>
          {PLAN_NAMES[type]} license active{until ? `, until ${until}` : ''}.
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
