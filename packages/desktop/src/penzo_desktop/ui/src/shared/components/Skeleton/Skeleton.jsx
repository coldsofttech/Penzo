/**
 * Grey shapes where content is about to appear. Screen readers hear "Loading" instead.
 *
 * @param {{ layout?: 'cards' | 'rows', count?: number }} props
 */
export default function Skeleton({ layout = 'cards', count = 3 }) {
  return (
    <div className={`skeleton skeleton--${layout}`} role="status">
      <span className="skeleton-label">Loading…</span>
      {Array.from({ length: count }, (_, index) => (
        <div key={index} className="skeleton-item" aria-hidden="true">
          <span className="skeleton-block skeleton-icon" />
          <span className="skeleton-text">
            <span className="skeleton-block" />
            <span className="skeleton-block skeleton-short" />
          </span>
        </div>
      ))}
    </div>
  );
}
