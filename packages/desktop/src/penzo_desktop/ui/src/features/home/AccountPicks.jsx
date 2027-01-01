import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import { accountOption } from './accountOption.js';

function summaryOf(accounts, chosen) {
  if (chosen.length === accounts.length) return 'All accounts';
  if (!chosen.length) return 'No accounts';
  if (chosen.length > 2) return `${chosen.length} of ${accounts.length} accounts`;
  return accounts
    .filter((account) => chosen.includes(account.id))
    .map((account) => account.name)
    .join(', ');
}

/** Which open accounts a widget shows. `excluded` holds those unticked. */
export default function AccountPicks({ accounts, error, excluded, onChange }) {
  if (error) return <ErrorBanner message={error} />;
  if (!accounts) return <Skeleton />;
  const open = accounts.filter((account) => !account.closed_at);
  const chosen = open.map((account) => account.id).filter((id) => !excluded.includes(id));
  return (
    <ListSelect
      multiple
      label="Which accounts"
      value={chosen}
      summary={{ label: summaryOf(open, chosen), icon: 'wallet2' }}
      options={open.map(accountOption)}
      searchable
      onChoose={(id) =>
        onChange(chosen.includes(id) ? [...excluded, id] : excluded.filter((each) => each !== id))
      }
    />
  );
}
