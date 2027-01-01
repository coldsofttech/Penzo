import { show } from '../../../shared/components/DateField/dates.js';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import { moneyTone } from '../../../shared/moneyColours.js';

const pair = (row) => `${row.from_account_name} → ${row.to_account_name}`;

/** What moved between each pair of accounts over the period. */
export function RouteList({ routes, money }) {
  return (
    <ul className="widget-list" aria-label="By route">
      {routes.map((route) => (
        <li
          key={`${route.from_account_id} ${route.to_account_id} ${route.currency}`}
          className="transfer-route"
        >
          <span>
            <strong>{pair(route)}</strong>
            <small className="muted">
              {route.count} {route.count === 1 ? 'transfer' : 'transfers'}
            </small>
          </span>
          <strong>{money(route.amount_minor, route.currency)}</strong>
        </li>
      ))}
    </ul>
  );
}

/** The latest transfers; a row opens its transaction. */
export function TransferList({ items, money, onOpen }) {
  return (
    <ul className="widget-list" aria-label="Latest transfers">
      {items.map((item) => (
        <li key={item.id}>
          <button type="button" className="widget-row" onClick={() => onOpen(item)}>
            <span className="account-icon">
              <Icon name="arrow-left-right" />
            </span>
            <span>
              <strong>{pair(item)}</strong>
              <small className="muted">{show(item.date)}</small>
            </span>
            <strong className={moneyTone(item.amount_minor, true)}>
              {money(item.amount_minor, item.currency)}
            </strong>
          </button>
        </li>
      ))}
    </ul>
  );
}
