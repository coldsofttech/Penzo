import CategoryIcon from '../../../shared/components/CategoryIcon/CategoryIcon.jsx';
import Icon from '../../../shared/components/Icon/Icon.jsx';

/** The largest accounts, banks, categories or merchants, with what went in and out of each. */
export default function MoneyRows({ rows, show, view, icons, money }) {
  return (
    <ul className="balance-list">
      {rows.map((row) => (
        <li key={row.key} className="balance-row">
          {show === 'category' ? (
            <CategoryIcon name={icons.get(row.key)} />
          ) : (
            <span className="account-icon">
              <Icon name={row.icon} />
            </span>
          )}
          <span className="name">{row.label}</span>
          <span className="flows">
            {view !== 'out' && <strong className="money-in">{money(row.money_in_minor)}</strong>}
            {view !== 'in' && <strong className="money-out">{money(row.money_out_minor)}</strong>}
          </span>
        </li>
      ))}
    </ul>
  );
}
