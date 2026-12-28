import { useAccountsScope } from '../../hooks/useAccountsScope.js';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import ScopeToggle from '../../shared/components/ScopeToggle/ScopeToggle.jsx';
import TransactionsBoard from './TransactionsBoard.jsx';

/** The signed-in profile's transactions; the admin can also look at everyone's. */
export default function TransactionsScreen({ session, pageSize = 10 }) {
  const [scope, chooseScope] = useAccountsScope(session.profile_id);
  const toggle = (paging) => (
    <ScopeToggle
      label="Whose transactions"
      scope={scope}
      onScope={(next) => {
        chooseScope(next);
        paging.setPage(0);
      }}
    />
  );
  return (
    <TransactionsBoard
      session={session}
      pageSize={pageSize}
      everyone={Boolean(session.is_admin) && scope === 'all'}
      scopeToggle={session.is_admin ? toggle : undefined}
      heading={(data, add) => (
        <PageHeader
          icon="receipt"
          title="Transactions"
          summary={data ? `${data.total_count} found` : 'Money in and out'}
        >
          {add && <div className="header-actions">{add}</div>}
        </PageHeader>
      )}
    />
  );
}
