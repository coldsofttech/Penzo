import { useState } from 'react';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { PERIOD_OPTIONS } from '../transactions/periods.js';
import Choice from './Choice.jsx';
import { CurrencyField, ScopeChoice } from './settingsFields.jsx';
import { SIZES } from './sizes.js';

/** What the spending widget can be set to. Nothing changes until it is saved. */
export default function SpendingSettings({ settings, currencies, admin, onChange, onClose }) {
  const [draft, setDraft] = useState(settings);
  const set = (name) => (value) => setDraft((last) => ({ ...last, [name]: value }));
  const done = (changes) => {
    onChange(changes);
    onClose();
  };
  return (
    <EditDialog
      className="widget-settings"
      icon="sliders"
      title="Widget settings"
      subtitle="Spending by category"
      extra={{ label: 'Remove widget', onClick: () => done({ hidden: true }) }}
      onCancel={onClose}
      onSave={() => done(draft)}
    >
      <SelectField label="Size" value={draft.size} options={SIZES} onChange={set('size')} />
      <div className="setting-pair">
        <SelectField
          label="Widget period"
          value={draft.period}
          options={[{ value: '', label: 'Same as the page' }, ...PERIOD_OPTIONS]}
          onChange={set('period')}
        />
        <CurrencyField value={draft.currency} codes={currencies} onChange={set('currency')} />
      </div>
      <Choice
        label="Show"
        options={[
          ['chart', 'Chart'],
          ['details', 'Details'],
          ['both', 'Both'],
        ]}
        value={draft.parts}
        onChange={set('parts')}
      />
      <div className="setting-pair">
        <Choice
          label="Categories listed"
          options={[
            [3, 'Top 3'],
            [5, 'Top 5'],
          ]}
          value={draft.count}
          onChange={set('count')}
        />
        {admin && (
          <ScopeChoice label="Whose spending" value={draft.scope} onChange={set('scope')} />
        )}
      </div>
    </EditDialog>
  );
}
