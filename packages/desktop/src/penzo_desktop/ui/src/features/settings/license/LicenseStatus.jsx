const TYPES = { trial: 'Trial', pro: 'Pro' };

/** What the installed licence is worth: its type, expiry and the add-ons it unlocks. */
export default function LicenseStatus({ license }) {
  const { type, active, expires, detail, status, features } = license;
  const until = expires && new Date(expires).toLocaleDateString();
  return (
    <>
      {!type && <p>No license installed. You are on the Free plan.</p>}
      {type && active && (
        <p>
          {TYPES[type]} license active{until ? `, until ${until}` : ''}.
        </p>
      )}
      {type && !active && (
        <p>
          {TYPES[type]} license not active: {detail || String(status).replaceAll('_', ' ')}.
        </p>
      )}
      <ul>
        {features.map((feature) => (
          <li key={feature.id}>
            {feature.name}: {feature.unlocked ? 'unlocked' : 'locked'}
          </li>
        ))}
      </ul>
    </>
  );
}
