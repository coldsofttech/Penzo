import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';

/** Shown when the filters leave no account to list. */
export default function NoMatches({ total, onClear }) {
  return (
    <div className="card accounts-empty" role="status">
      <EmptyState icon="search">No accounts match these filters.</EmptyState>
      <p className="muted">
        {total === 1 ? 'Your account is' : `All ${total} of your accounts are`} hidden. Try another
        search, or clear the filters.
      </p>
      <button type="button" className="button-primary" onClick={onClear}>
        <Icon name="x-lg" /> Show all accounts
      </button>
    </div>
  );
}
