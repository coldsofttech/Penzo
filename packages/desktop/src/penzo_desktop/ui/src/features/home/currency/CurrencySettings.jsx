import { useState } from 'react';
import EditDialog from '../../../shared/components/EditDialog/EditDialog.jsx';
import SelectField from '../../../shared/components/SelectField/SelectField.jsx';
import { PERIOD_OPTIONS } from '../../transactions/periods.js';
import { ScopeChoice } from '../settingsFields.jsx';
import { SIZES } from '../sizes.js';

/** What a widget in one chosen currency can be set to. Nothing changes until it is saved. */
export default function CurrencySettings(props) {
  const { title, settings, codes, main, admin, onChange, onClose } = props;
  const [draft, setDraft] = useState(settings);
  const set = (name) => (value) => setDraft((last) => ({ ...last, [name]: value }));
  const done = (changes) => {
    onChange(changes);
    onClose();
  };
  const offered = [...new Set([...codes, draft.currency])].filter(Boolean).sort();
  return (
    <EditDialog
      className="widget-settings"
      icon="sliders"
      title="Widget settings"
      subtitle={title}
      extra={{ label: 'Remove widget', onClick: () => done({ hidden: true }) }}
      onCancel={onClose}
      onSave={() => done(draft)}
    >
      <SelectField
        label="Show in"
        value={draft.currency}
        options={[
          { value: '', label: `Main currency (${main})` },
          ...offered.map((code) => ({ value: code, label: code })),
        ]}
        onChange={set('currency')}
      />
      <SelectField
        label="Widget period"
        value={draft.period}
        options={[{ value: '', label: 'Same as the page' }, ...PERIOD_OPTIONS]}
        onChange={set('period')}
      />
      <SelectField label="Size" value={draft.size} options={SIZES} onChange={set('size')} />
      {admin && <ScopeChoice label="Whose money" value={draft.scope} onChange={set('scope')} />}
    </EditDialog>
  );
}
