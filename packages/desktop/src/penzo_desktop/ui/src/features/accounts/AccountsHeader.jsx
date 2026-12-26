import Icon from '../../shared/components/Icon/Icon.jsx';

/** The top of the Accounts page: its title, how many there are and the main action. */
export default function AccountsHeader({ count, children }) {
  const summary = count ? `${count} ${count === 1 ? 'account' : 'accounts'} · ` : '';
  return (
    <header className="accounts-header">
      <span className="account-icon account-icon--header">
        <Icon name="wallet2" />
      </span>
      <div>
        <h1>Accounts</h1>
        <p className="muted">{summary}Private to your profile</p>
      </div>
      {children}
    </header>
  );
}
