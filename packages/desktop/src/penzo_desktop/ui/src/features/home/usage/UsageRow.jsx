const NAMES = new Map([
  ['families', 'Families on this computer'],
  ['adults', 'Adult profiles'],
  ['juniors', 'Junior profiles'],
  ['current', 'Current accounts'],
  ['savings', 'Savings and other accounts'],
  ['credit', 'Credit cards and finance'],
  ['institutions', 'Your own banks and companies'],
  ['merchants', 'Your own merchants'],
  ['categories', 'Your own categories'],
  ['subcategories', 'Your own subcategories, most in one category'],
]);

/** One limit: what is used of what is allowed, with a bar. */
export default function UsageRow({ row: { key, used, limit } }) {
  const name = NAMES.get(key) ?? key;
  const full = limit !== null && used >= limit;
  const share = limit ? Math.min(100, (used / limit) * 100) : 0;
  return (
    <li className={`usage-row${full ? ' full' : ''}`}>
      <span>{name}</span>
      <strong>{limit === null ? `${used} · No limit` : `${used} of ${limit}`}</strong>
      <span
        className="bar"
        role="meter"
        aria-label={name}
        aria-valuemin={0}
        aria-valuemax={limit ?? used}
        aria-valuenow={limit === null ? used : Math.min(used, limit)}
      >
        <span style={{ width: `${share}%` }} />
      </span>
    </li>
  );
}
