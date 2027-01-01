import Icon from '../../../shared/components/Icon/Icon.jsx';
import { TYPE_ICONS } from '../../../shared/accountIcons.js';
import { balanceParts } from '../../accounts/opening.js';
import { typeLabel } from '../../accounts/types.js';
import TrendLine from './TrendLine.jsx';

/** One account and what it holds; it opens the account. */
export default function AccountLine({ account, points, money, onOpen }) {
  const { name, type, currency, owner, balance_minor: balance } = account;
  const amount = (minor) => money(minor, currency);
  return (
    <li>
      <button type="button" className="widget-row" onClick={onOpen}>
        <span className="account-icon">
          <Icon name={TYPE_ICONS.get(type) ?? 'folder'} />
        </span>
        <span>
          <strong>{name}</strong>
          <small className="muted">{[typeLabel(type), owner].filter(Boolean).join(' · ')}</small>
          {points && <TrendLine {...{ name, points }} money={amount} />}
        </span>
        <span className="row-figure">
          {balance === null ? (
            <small className="muted">No opening balance</small>
          ) : (
            <>
              <small className="muted">{balanceParts(balance, type, currency).label}</small>
              <strong>{amount(Math.abs(balance))}</strong>
            </>
          )}
          {(account.other_currencies ?? []).map(
            (held) =>
              held.balance_minor !== null && (
                <small key={held.currency}>
                  {money(Math.abs(held.balance_minor), held.currency)}
                </small>
              ),
          )}
        </span>
      </button>
    </li>
  );
}
