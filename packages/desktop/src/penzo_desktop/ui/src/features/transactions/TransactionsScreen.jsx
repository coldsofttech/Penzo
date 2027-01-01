import { useState } from 'react';
import { useAccountsScope } from '../../hooks/useAccountsScope.js';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import ImportButton from '../accounts/import/ImportButton.jsx';
import { useImporting } from '../accounts/import/useImporting.js';
import ScopeToggle from '../../shared/components/ScopeToggle/ScopeToggle.jsx';
import TransactionImport from './TransactionImport.jsx';
import TransactionsBoard from './TransactionsBoard.jsx';

/**
 * The signed-in profile's transactions; the admin can also look at everyone's. A `target`
 * narrows the list to one transaction's account and day, and opens it.
 */
export default function TransactionsScreen({ session, pageSize = 10, target }) {
  const [saved, chooseScope] = useAccountsScope(session.profile_id);
  // Another profile's transaction is only among everyone's, until a scope is chosen here.
  const [wanted, setWanted] = useState(target?.everyone ? 'all' : null);
  const scope = wanted ?? saved;
  const { importing, start, done } = useImporting();
  // The accounts a statement can go to, as the list had them when importing began.
  const [targets, setTargets] = useState([]);
  const toggle = (paging) => (
    <ScopeToggle
      label="Whose transactions"
      scope={scope}
      onScope={(next) => {
        setWanted(null);
        chooseScope(next);
        paging.setPage(0);
      }}
    />
  );
  // No account to open afterwards: the import always comes back to this list.
  if (importing) return <TransactionImport accounts={targets} onDone={() => done()} />;
  return (
    <TransactionsBoard
      session={session}
      pageSize={pageSize}
      target={target}
      everyone={Boolean(session.is_admin) && scope === 'all'}
      scopeToggle={session.is_admin ? toggle : undefined}
      heading={(data, add, accounts = []) => (
        <PageHeader
          icon="receipt"
          title="Transactions"
          summary={data ? `${data.total_count} found` : 'Money in and out'}
        >
          {add && (
            <ImportButton
              accounts={accounts}
              onClick={() => {
                setTargets(accounts);
                start();
              }}
            >
              {add}
            </ImportButton>
          )}
        </PageHeader>
      )}
    />
  );
}
