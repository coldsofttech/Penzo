import { useState } from 'react';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import Choice from './Choice.jsx';
import { SIZES } from './sizes.js';
import { useAccounts } from './useAccounts.js';

const SHOWS = [
  { value: 'total', label: 'Total only' },
  { value: 'type', label: 'By account type' },
  { value: 'bank', label: 'By bank & company' },
  { value: 'top3', label: 'Top 3 accounts' },
  { value: 'top5', label: 'Top 5 accounts' },
  { value: 'all', label: 'All accounts' },
];

/** What the balance widget can be set to. Nothing changes until it is saved. */
export default function BalanceSettings({ settings, admin, onChange, onClose }) {
  const [draft, setDraft] = useState(settings);
  const set = (name) => (value) => setDraft((last) => ({ ...last, [name]: value }));
  // Follows the choice in the dialog, which may not be saved yet.
  const { accounts, error } = useAccounts(admin && draft.scope === 'family');
  const open = (accounts ?? []).filter((each) => !each.closed_at);
  const codes = [...new Set([settings.currency, ...open.map((each) => each.currency)])];
  const count = (id, counted) =>
    set('excluded')(
      counted ? draft.excluded.filter((each) => each !== id) : [...draft.excluded, id],
    );
  const done = (changes) => {
    onChange(changes);
    onClose();
  };
  return (
    <EditDialog
      className="widget-settings"
      icon="sliders"
      title="Widget settings"
      subtitle="Total balance"
      extra={{ label: 'Remove widget', onClick: () => done({ hidden: true }) }}
      onCancel={onClose}
      onSave={() => done(draft)}
    >
      <SelectField label="Size" value={draft.size} options={SIZES} onChange={set('size')} />
      <div className="setting-pair">
        <SelectField label="Show" value={draft.show} options={SHOWS} onChange={set('show')} />
        <SelectField
          label="Currency"
          value={draft.currency}
          options={[
            { value: '', label: 'Automatic' },
            ...codes.filter(Boolean).map((code) => ({ value: code, label: code })),
          ]}
          onChange={set('currency')}
        />
      </div>
      {admin && (
        <Choice
          label="Whose accounts"
          options={[
            ['own', 'Mine'],
            ['family', 'Family'],
          ]}
          value={draft.scope}
          onChange={set('scope')}
        />
      )}
      <fieldset className="account-picks">
        <legend>Which accounts</legend>
        {error && <ErrorBanner message={error} />}
        {!accounts && !error && <Skeleton />}
        {open.map((account) => (
          <label key={account.id}>
            <input
              type="checkbox"
              checked={!draft.excluded.includes(account.id)}
              onChange={(event) => count(account.id, event.target.checked)}
            />
            {account.name} <span className="muted">{account.currency}</span>
          </label>
        ))}
      </fieldset>
    </EditDialog>
  );
}
