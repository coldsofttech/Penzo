import Icon from '../../../shared/components/Icon/Icon.jsx';

const NAMES = new Intl.DateTimeFormat('en-GB', { month: 'long', year: 'numeric', timeZone: 'UTC' });
const named = (month) => NAMES.format(new Date(`${month}-01T00:00:00Z`));

/**
 * A slim full width bar naming months. `action` adds a button to each month, and `onClose`
 * lets the whole bar be closed.
 */
export function MissingBar({ label, months, action, onAction, onClose }) {
  if (months.length === 0) return null;
  return (
    <div className="missing-bar" role="status">
      <Icon name="calendar-x" />
      <strong>{label}</strong>
      <ul>
        {months.map((month) => (
          <li key={month}>
            {named(month)}
            {action && (
              <button
                type="button"
                className="missing-bar-action"
                aria-label={`${action} for ${named(month)}`}
                onClick={() => onAction(month)}
              >
                {action}
              </button>
            )}
          </li>
        ))}
      </ul>
      {onClose && (
        <button type="button" className="banner-close" aria-label="Dismiss" onClick={onClose}>
          <Icon name="x-lg" />
        </button>
      )}
    </div>
  );
}
