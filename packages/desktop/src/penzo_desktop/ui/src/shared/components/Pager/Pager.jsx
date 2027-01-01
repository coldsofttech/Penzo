import { PAGE_SIZES } from '../../pageSizes.js';
import Icon from '../Icon/Icon.jsx';

/** Moves between the pages of a list and picks how many entries each one shows. */
export default function Pager({ total, view, paging }) {
  const { current, pages, start, shown } = view;
  const { size, setPage, setSize } = paging;
  // Nothing to page through, even at the smallest size.
  if (total <= PAGE_SIZES[0]) return null;
  const step = (label, icon, page) => (
    <button
      type="button"
      aria-label={label}
      disabled={page < 0 || page >= pages}
      onClick={() => setPage(page)}
    >
      <Icon name={icon} />
    </button>
  );
  return (
    <nav className="pager" aria-label="Pages">
      <label>
        Per page
        <select value={size} onChange={(event) => setSize(Number(event.target.value))}>
          {PAGE_SIZES.map((option) => (
            <option key={option} value={option}>
              {option}
            </option>
          ))}
        </select>
      </label>
      <span role="status">
        {start + 1}–{start + shown.length} of {total}
      </span>
      {step('Previous page', 'chevron-left', current - 1)}
      {step('Next page', 'chevron-right', current + 1)}
    </nav>
  );
}
