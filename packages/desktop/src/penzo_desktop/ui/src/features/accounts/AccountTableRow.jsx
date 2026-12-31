import Icon from '../../shared/components/Icon/Icon.jsx';
import Converted from '../../shared/components/ShowIn/Converted.jsx';
import accountActions from './accountActions.js';
import AccountTags from './AccountTags.jsx';
import { BalanceDate } from './BalanceFigure.jsx';
import OtherFigures from './OtherFigures.jsx';
import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import { DETAIL_COLUMNS } from './columns.js';
import { moneyTone } from '../../shared/moneyColours.js';
import { TYPE_ICONS } from './types.js';

const details = (list) =>
  list.map((detail) => (
    <span key={detail.name} title={detail.label}>
      {detail.text}
    </span>
  ));

/** One account as a table row, with its actions. */
export default function AccountTableRow({ row, columns, ...on }) {
  const { account, values, shownNumbers, figure } = row;
  const actions = accountActions(account, on);
  return (
    // A mouse shortcut: the name is the button that keyboard and screen reader users press.
    <tr
      className={account.closed_at ? 'account--closed' : undefined}
      onClick={(event) => {
        if (!event.target.closest('button, .menu')) on.onView();
      }}
    >
      <th scope="row">
        <div className="accounts-table-name">
          <span className="account-icon">
            <Icon name={TYPE_ICONS.get(account.type) ?? 'folder'} />
          </span>
          <span className="account-text">
            <button type="button" className="account-open" onClick={on.onView}>
              <strong>{values.name}</strong>
            </button>
          </span>
          <AccountTags account={account} />
        </div>
      </th>
      {columns.map(([column]) =>
        DETAIL_COLUMNS.has(column) ? (
          <td key={column} className="accounts-table-details">
            {details(Reflect.get(shownNumbers, column))}
          </td>
        ) : column === 'balance' ? (
          <td key={column}>
            {figure && <span className={moneyTone(figure.minor)}>{figure.amount}</span>}
            {/* The column says Balance, so only other wordings need saying. */}
            {figure && figure.label !== 'Balance' && <small> {figure.label}</small>}
            {figure && <BalanceDate date={figure.net ? account.net_date : account.balance_date} />}
            {figure && (
              <Converted id={`${account.id}:${account.currency}`} currency={account.currency} />
            )}
            <OtherFigures account={account} />
          </td>
        ) : (
          <td key={column}>{Reflect.get(values, column)}</td>
        ),
      )}
      <td>
        {actions.length > 0 && (
          <ActionsMenu label={`Actions for ${account.name}`} actions={actions} />
        )}
      </td>
    </tr>
  );
}
