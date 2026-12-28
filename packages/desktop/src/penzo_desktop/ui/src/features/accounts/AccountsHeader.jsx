import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';

/** The top of the Accounts page: its title, how many there are and the main action. */
export default function AccountsHeader({ name, count, others, children }) {
  const summary = [
    count && `${count} ${count === 1 ? 'account' : 'accounts'}`,
    others && "Others' accounts are view only",
  ]
    .filter(Boolean)
    .join(' · ');
  return (
    <PageHeader icon="wallet2" title={name ? `Accounts - ${name}` : 'Accounts'} summary={summary}>
      {children}
    </PageHeader>
  );
}
