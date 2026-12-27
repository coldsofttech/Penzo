import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import SegmentedToggle from '../../shared/components/SegmentedToggle/SegmentedToggle.jsx';
import { PAGE_SIZES } from '../../shared/pageSizes.js';

const CHOICES = [
  ['cards', 'Cards'],
  ['rows', 'Rows'],
];

/** How the Accounts and Banks & companies pages list their entries. A change applies at once. */
export default function AccountsViewSettings({ view, onView, pageSize, onPageSize }) {
  return (
    <section className="card" aria-label="Accounts display">
      <CardHeading
        icon="layout-text-window"
        title="Accounts display"
        help="Changes apply at once. Banks & companies uses the same choices."
      />
      <div className="setting-rows">
        <div>
          <span>Show accounts as</span>
          <SegmentedToggle
            label="Show accounts as"
            options={CHOICES}
            value={view}
            onChange={onView}
          />
        </div>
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
      </div>
    </section>
  );
}
