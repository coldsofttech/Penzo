import { useCallback, useState } from 'react';
import { getSpending } from '../../api/transactions/index.js';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { useLoaded } from '../../hooks/useLoaded.js';
import Choice from './Choice.jsx';
import { CurrencyField } from './settingsFields.jsx';
import { SIZES } from './sizes.js';

/** What the spending chart can be set to. Nothing changes until it is saved. */
export default function ChartSettings({ title, range, settings, onChange, onClose }) {
  const [draft, setDraft] = useState(settings);
  const set = (name) => (value) => setDraft((last) => ({ ...last, [name]: value }));
  const done = (changes) => {
    onChange(changes);
    onClose();
  };
  const { date_from, date_to } = range;
  const load = useCallback(() => getSpending({ date_from, date_to }), [date_from, date_to]);
  const { value: rows, error } = useLoaded(load, []);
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
      {error && <ErrorBanner message={error} />}
      <div className="setting-pair">
        <SelectField label="Size" value={draft.size} options={SIZES} onChange={set('size')} />
        <CurrencyField
          value={draft.currency}
          codes={[...new Set(rows.map((row) => row.currency))]}
          onChange={set('currency')}
        />
      </div>
      <Choice
        label="Chart"
        options={[
          ['donut', 'Donut'],
          ['pie', 'Pie'],
          ['bar', 'Bar'],
        ]}
        value={draft.kind}
        onChange={set('kind')}
      />
      <Choice
        label="Spending by"
        options={[
          ['category', 'Categories'],
          ['merchant', 'Merchants'],
        ]}
        value={draft.by}
        onChange={set('by')}
      />
      {draft.kind !== 'bar' && (
        <label className="check-row">
          <input
            type="checkbox"
            checked={draft.details}
            onChange={(event) => set('details')(event.target.checked)}
          />
          Show details
        </label>
      )}
    </EditDialog>
  );
}
