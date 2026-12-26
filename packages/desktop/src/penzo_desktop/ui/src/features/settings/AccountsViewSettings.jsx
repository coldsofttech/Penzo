const CHOICES = [
  ['cards', 'Cards'],
  ['rows', 'Rows'],
];

/** How the Accounts page lists accounts. A change applies at once. */
export default function AccountsViewSettings({ view, onView }) {
  return (
    <section className="card" aria-label="Accounts display">
      <h2>Accounts display</h2>
      <fieldset className="view-choice">
        <legend>Show accounts as</legend>
        {CHOICES.map(([value, label]) => (
          <label key={value} className="choice">
            <input
              type="radio"
              name="accounts-view"
              checked={view === value}
              onChange={() => onView(value)}
            />{' '}
            {label}
          </label>
        ))}
      </fieldset>
    </section>
  );
}
