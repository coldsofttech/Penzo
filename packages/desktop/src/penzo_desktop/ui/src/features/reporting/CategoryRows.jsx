import CategoryIcon from '../../shared/components/CategoryIcon/CategoryIcon.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { percent } from '../home/slices.js';
import { useWithin } from './useBreakdown.js';

/** An amount's part of the total, as a bar and as text. */
function Share({ minor, total }) {
  const part = total > 0 ? (Math.max(minor, 0) / total) * 100 : 0;
  return (
    <span className="report-share">
      <svg className="report-bar" aria-hidden="true">
        <rect width={`${Math.min(part, 100)}%`} height="100%" />
      </svg>
      <span>{percent(part)}</span>
    </span>
  );
}

function Subcategories({ period, everyone, category, icons, total, money }) {
  const { rows, error } = useWithin(period, category, everyone);
  // A category's own money is listed under its own ID.
  const plain = category.merchant === undefined && category.account_id === undefined;
  if (error || !rows) {
    return (
      <tr className="report-sub">
        <td colSpan={3}>{error ? <span role="alert">{error}</span> : 'Loading…'}</td>
      </tr>
    );
  }
  return rows
    .filter((row) => row.currency === category.currency)
    .map((row) => (
      <tr key={row.category_id} className="report-sub">
        <th scope="row">
          <span className="report-name">
            <CategoryIcon name={row.merchant ? 'shop' : icons.get(row.category_id)} />
            {plain && row.category_id === category.category_id
              ? 'No subcategory'
              : row.category_name}
          </span>
        </th>
        <td>{money(row.spent_minor)}</td>
        <td>
          <Share minor={row.spent_minor} total={total} />
        </td>
      </tr>
    ));
}

/** The icon of a line: its category's, or one for a merchant or an account. */
function iconOf(row, icons) {
  if (row.account_id !== undefined) return 'wallet2';
  return row.merchant === undefined ? icons.get(row.category_id) : 'shop';
}

/** A category's, merchant's or account's line in the table; opened, what it holds follows it. */
export default function CategoryRows({ row, open, onToggle, ...within }) {
  const { icons, total, money } = within;
  return (
    <>
      <tr className="report-top">
        <th scope="row">
          <button type="button" className="report-toggle" aria-expanded={open} onClick={onToggle}>
            <Icon name={open ? 'chevron-down' : 'chevron-right'} />
            <CategoryIcon name={iconOf(row, icons)} />
            <span>{row.category_name}</span>
          </button>
        </th>
        <td>{money(row.spent_minor)}</td>
        <td>
          <Share minor={row.spent_minor} total={total} />
        </td>
      </tr>
      {open && <Subcategories category={row} {...within} />}
    </>
  );
}
