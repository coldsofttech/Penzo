import accountActions from './accountActions.js';
import AccountSummary from './AccountSummary.jsx';
import AccountTags from './AccountTags.jsx';
import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import { storedNumbers } from './details.js';

/** One account as a card, with its actions. */
export default function AccountRow({ account, ...on }) {
  const actions = accountActions(account, on);
  return (
    <li className={account.closed_at ? 'account account--closed' : 'account'}>
      {/* Covers the card, under the menu. */}
      <button
        type="button"
        className="account-cover"
        aria-label={`View ${account.name}`}
        onClick={on.onView}
      />
      <AccountSummary {...account} numbers={storedNumbers(account)} endingsOnly>
        {account.owner && (
          <span className="tag" title="User name">
            {account.owner}
          </span>
        )}
        <AccountTags account={account} />
      </AccountSummary>
      {actions.length > 0 && (
        <ActionsMenu label={`Actions for ${account.name}`} actions={actions} />
      )}
    </li>
  );
}
