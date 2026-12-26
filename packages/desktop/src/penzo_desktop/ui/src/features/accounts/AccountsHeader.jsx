import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';

/** The top of the Accounts page: its title, how many there are and the main action. */
export default function AccountsHeader({ count, children }) {
  const summary = count ? `${count} ${count === 1 ? 'account' : 'accounts'} · ` : '';
  return (
    <PageHeader icon="wallet2" title="Accounts" summary={`${summary}Private to your profile`}>
      {children}
    </PageHeader>
  );
}
