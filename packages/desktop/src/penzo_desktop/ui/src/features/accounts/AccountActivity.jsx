import { useState } from 'react';
import AccountTransactions from './AccountTransactions.jsx';
import { AccountStatements } from './statements/AccountStatements.jsx';

/** One account's transactions and statements. A change to either reads the other again. */
export function AccountActivity({ account, session, pageSize, onChanged }) {
  const [versions, setVersions] = useState({ transactions: 0, statements: 0 });
  // How much to add to each version, so that list reads again.
  const bump = (transactions, statements) => {
    setVersions((before) => ({
      transactions: before.transactions + transactions,
      statements: before.statements + statements,
    }));
    onChanged?.();
  };
  return (
    <>
      <AccountTransactions
        key={`transactions:${versions.transactions}`}
        account={account}
        session={session}
        pageSize={pageSize}
        onChanged={() => bump(0, 1)}
      />
      <AccountStatements
        key={`statements:${versions.statements}`}
        account={account}
        onChanged={() => bump(1, 1)}
      />
    </>
  );
}
