import Icon from '../../../shared/components/Icon/Icon.jsx';
import { monthName } from '../../../shared/missingMonths.js';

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
            {monthName(month)}
            {action && (
              <button
                type="button"
                className="missing-bar-action"
                aria-label={`${action} for ${monthName(month)}`}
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
