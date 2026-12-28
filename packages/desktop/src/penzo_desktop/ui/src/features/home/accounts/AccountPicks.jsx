import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../../shared/components/Skeleton/Skeleton.jsx';
import { useOwnedAccounts } from './useBalances.js';

/** Tick the accounts to show. `excluded` holds those unticked. */
export default function AccountPicks({ everyone, excluded, onChange }) {
  const { data, error } = useOwnedAccounts(everyone);
  const toggle = (id, shown) =>
    onChange(shown ? excluded.filter((each) => each !== id) : [...excluded, id]);
  return (
    <fieldset className="account-picks">
      <legend>Which accounts</legend>
      {error && <ErrorBanner message={error} />}
      {!data && !error && <Skeleton />}
      {data
        ?.filter((account) => !account.closed_at)
        .map((account) => (
          <label key={account.id}>
            <input
              type="checkbox"
              checked={!excluded.includes(account.id)}
              onChange={(event) => toggle(account.id, event.target.checked)}
            />
            {account.name} <span className="muted">{account.owner ?? account.currency}</span>
          </label>
        ))}
    </fieldset>
  );
}
