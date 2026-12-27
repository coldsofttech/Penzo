const SCOPES = [
  ['own', 'Own'],
  ['all', 'All profiles'],
];

/** Switches the admin's list between their own accounts and every profile's. */
export default function ScopeToggle({ scope, onScope }) {
  return (
    <div className="scope-toggle" role="group" aria-label="Whose accounts">
      {SCOPES.map(([id, label]) => (
        <button key={id} type="button" aria-pressed={scope === id} onClick={() => onScope(id)}>
          {label}
        </button>
      ))}
    </div>
  );
}
