import { useState } from 'react';
import EditDialog from '../../../shared/components/EditDialog/EditDialog.jsx';
import ListSelect from '../../../shared/components/ListSelect/ListSelect.jsx';
import SelectField from '../../../shared/components/SelectField/SelectField.jsx';
import { PERIOD_OPTIONS } from '../../transactions/periods.js';
import Choice from '../Choice.jsx';
import ProNotice from '../ProNotice.jsx';
import { CurrencyField, ScopeChoice } from '../settingsFields.jsx';
import SizeField from '../SizeField.jsx';
import { removeWidget } from '../removeWidget.js';

export const PRO_SHOWS = ['trend', 'category', 'merchant'];

const SHOWS = [
  { value: 'total', label: 'Totals only', icon: 'calculator' },
  { value: 'trend', label: 'Monthly trend', icon: 'graph-up' },
  { value: 'account', label: 'By account', icon: 'wallet2' },
  { value: 'institution', label: 'By bank or company', icon: 'bank' },
  { value: 'category', label: 'Top categories', icon: 'tag' },
  { value: 'merchant', label: 'By merchant', icon: 'shop' },
];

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
      extra={removeWidget(done)}
      onCancel={onClose}
      onSave={() => done(draft)}
    >
      <div className="setting-pair">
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
        {admin && <ScopeChoice label="Whose money" value={draft.scope} onChange={set('scope')} />}
      </div>
      <ListSelect
        label="Show"
        value={draft.show}
        options={SHOWS.map((each) => ({ ...each, pro: !pro && PRO_SHOWS.includes(each.value) }))}
        onChoose={choose}
      />
      {refused && <ProNotice message="Monthly trend, top categories and merchants need Pro." />}
      <SizeField value={draft.size} onChange={set('size')} />
      <div className="setting-pair">
        <SelectField
          label="Widget period"
          value={draft.period}
          options={[{ value: '', label: 'Same as the page' }, ...PERIOD_OPTIONS]}
          onChange={set('period')}
        />
        <CurrencyField value={draft.currency} codes={currencies} onChange={set('currency')} />
      </div>
    </EditDialog>
  );
}
