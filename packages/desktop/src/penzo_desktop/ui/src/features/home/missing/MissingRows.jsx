import Icon from '../../../shared/components/Icon/Icon.jsx';
import { monthName } from '../../../shared/missingMonths.js';

/** A warning is one row for each account; tracked months get a row each, to be marked alone. */
const rowsOf = (listed, tracking) =>
  listed.flatMap((account) =>
    (tracking ? account.months.map((month) => [month]) : [account.months]).map((months) => ({
      ...account,
      months,
    })),
  );

/** Each account's missing months, listed like notifications. */
export default function MissingRows({ listed, tracking, onOpen, onDismiss, onClose }) {
  return (
    <ul className="widget-list">
      {rowsOf(listed, tracking).map(({ account_id: id, name, months }) => {
        const text = months.map(monthName).join(', ');
        return (
          <li key={`${id} ${months[0]}`} className="missing-row">
            <button type="button" className="widget-row" onClick={onOpen}>
              <span className="account-icon">
                <Icon name="calendar-x" />
              </span>
              <span>
                <strong>{name}</strong>
                <small className="muted">{text}</small>
              </span>
              <Icon name="chevron-right" />
            </button>
            {tracking ? (
              <button
                type="button"
                className="missing-row-action"
                aria-label={`Nothing to import for ${name} in ${text}`}
                onClick={() => onDismiss(id, months[0])}
              >
                Nothing to import
              </button>
            ) : (
              <button
                type="button"
                className="missing-row-action"
                aria-label={`Dismiss ${name}`}
                onClick={() => onClose(id, months)}
              >
                <Icon name="x-lg" />
              </button>
            )}
          </li>
        );
      })}
    </ul>
  );
}
