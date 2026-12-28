import { useState } from 'react';
import EditDialog from '../../../shared/components/EditDialog/EditDialog.jsx';
import ListSelect from '../../../shared/components/ListSelect/ListSelect.jsx';
import SelectField from '../../../shared/components/SelectField/SelectField.jsx';
import { PERIOD_OPTIONS } from '../../transactions/periods.js';
import Choice from '../Choice.jsx';
import { CurrencyField, ScopeChoice } from '../settingsFields.jsx';
import { SIZES } from '../sizes.js';

export const PRO_SHOWS = ['trend', 'category', 'merchant'];

const SHOWS = [
  { value: 'total', label: 'Totals only', icon: 'calculator' },
  { value: 'trend', label: 'Monthly trend', icon: 'graph-up' },
  { value: 'account', label: 'By account', icon: 'wallet2' },
  { value: 'institution', label: 'By bank or company', icon: 'bank' },
  { value: 'category', label: 'Top categories', icon: 'tag' },
  { value: 'merchant', label: 'By merchant', icon: 'shop' },
];

// A square money widget shows everything chosen, not only the summary.
const MONEY_SIZES = SIZES.map((size) =>
  size.value === 'square' ? { ...size, label: 'Square: one column' } : size,
);

/** What a money widget can be set to. Nothing changes until it is saved. */
export default function MoneySettings(props) {
  const { settings, currencies, admin, pro, onChange, onClose } = props;
  const [draft, setDraft] = useState(settings);
  const [refused, setRefused] = useState(false);
  const set = (name) => (value) => setDraft((last) => ({ ...last, [name]: value }));
  const choose = (show) => {
    const locked = PRO_SHOWS.includes(show) && !pro;
    setRefused(locked);
    if (!locked) set('show')(show);
  };
  const done = (changes) => {
    onChange(changes);
    onClose();
  };
  return (
    <EditDialog
      className="widget-settings"
      icon="sliders"
      title="Widget settings"
      subtitle="Money in / Money out"
      extra={{ label: 'Remove widget', onClick: () => done({ hidden: true }) }}
      onCancel={onClose}
      onSave={() => done(draft)}
    >
      <Choice
        label="Money"
        options={[
          ['in', 'In'],
          ['out', 'Out'],
          ['both', 'Both'],
        ]}
        value={draft.view}
        onChange={set('view')}
      />
      <ListSelect
        label="Show"
        value={draft.show}
        options={SHOWS.map((each) => ({ ...each, pro: !pro && PRO_SHOWS.includes(each.value) }))}
        onChoose={choose}
      />
      {refused && <p role="alert">Monthly trend, top categories and merchants need Pro.</p>}
      <SelectField label="Size" value={draft.size} options={MONEY_SIZES} onChange={set('size')} />
      <div className="setting-pair">
        <SelectField
          label="Widget period"
          value={draft.period}
          options={[{ value: '', label: 'Same as the page' }, ...PERIOD_OPTIONS]}
          onChange={set('period')}
        />
        <CurrencyField value={draft.currency} codes={currencies} onChange={set('currency')} />
      </div>
      {admin && <ScopeChoice label="Whose money" value={draft.scope} onChange={set('scope')} />}
    </EditDialog>
  );
}
