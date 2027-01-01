import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import NoMatches from '../../shared/components/NoMatches/NoMatches.jsx';

/** The empty list: filters that leave nothing, or no transactions at all. */
export default function EmptyTransactions({ filtered, canAdd, fixedAccount, onClear, children }) {
  if (filtered) {
    return (
      <NoMatches
        title="No transactions match"
        hint="Try another search, or clear the filters."
        clearLabel="Clear filters"
        onClear={onClear}
      />
    );
  }
  return (
    <div className="card accounts-empty">
      <EmptyState icon="receipt">No transactions yet.</EmptyState>
      <p className="muted">
        {canAdd
          ? 'Add your first transaction, or import a statement from Accounts.'
          : fixedAccount
            ? 'Transactions cannot be added to this account.'
            : 'Add an account in Accounts first, then import a statement or add transactions.'}
      </p>
      {children}
    </div>
  );
}
