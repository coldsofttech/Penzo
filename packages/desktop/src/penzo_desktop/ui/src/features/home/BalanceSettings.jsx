import { useState } from 'react';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import AccountPicks from './AccountPicks.jsx';
import { CurrencyField, ScopeChoice } from './settingsFields.jsx';
import { useAccounts } from './useAccounts.js';
import SizeField from './SizeField.jsx';
import { removeWidget } from './removeWidget.js';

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
  const codes = open.map((each) => each.currency);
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
      extra={removeWidget(done)}
      onCancel={onClose}
      onSave={() => done(draft)}
    >
      <SizeField value={draft.size} onChange={set('size')} />
      <div className="setting-pair">
        <SelectField label="Show" value={draft.show} options={SHOWS} onChange={set('show')} />
        <CurrencyField value={draft.currency} codes={codes} onChange={set('currency')} />
      </div>
      <div className="setting-pair">
        {admin && (
          <ScopeChoice label="Whose accounts" value={draft.scope} onChange={set('scope')} />
        )}
        <AccountPicks
          {...{ accounts, error }}
          excluded={draft.excluded}
          onChange={set('excluded')}
        />
      </div>
    </EditDialog>
  );
}
