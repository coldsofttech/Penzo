import { PAGE_SIZES } from '../../shared/pageSizes.js';

const CHOICES = [
  ['cards', 'Cards'],
  ['rows', 'Rows'],
];

/** How the Accounts and Banks & companies pages list their entries. A change applies at once. */
export default function AccountsViewSettings({ view, onView, pageSize, onPageSize }) {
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
      <label className="page-size-choice">
        Entries per page
        <select value={pageSize} onChange={(event) => onPageSize(Number(event.target.value))}>
          {PAGE_SIZES.map((size) => (
            <option key={size} value={size}>
              {size}
            </option>
          ))}
        </select>
      </label>
      <p className="muted">Banks &amp; companies uses the same choices.</p>
    </section>
  );
}
