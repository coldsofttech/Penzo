import Icon from '../../shared/components/Icon/Icon.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import AddWidget from './AddWidget.jsx';
import CustomRange from './CustomRange.jsx';
import { PERIOD_OPTIONS, customPeriod, isCustom, periodFilters } from '../transactions/periods.js';

const OPTIONS = [...PERIOD_OPTIONS, { value: 'custom', label: 'Custom' }];

/** The page's period and the gear; while customising, a button to add widgets. */
export default function HomeToolbar({ period, onPeriod, editing, onEditing, addable, onAdd }) {
  return (
    <div className="home-toolbar">
      {editing && <span className="muted widget-hint">Drag widgets to move them.</span>}
      <SelectField
        label="Period"
        value={isCustom(period) ? 'custom' : period}
        options={OPTIONS}
        // A range starts as the one on show.
        onChange={(value) =>
          onPeriod(value === 'custom' ? customPeriod(periodFilters(period)) : value)
        }
      />
      {isCustom(period) && <CustomRange {...{ period, onPeriod }} />}
      {editing && <AddWidget options={addable} onAdd={onAdd} />}
      <button
        type="button"
        className={`home-gear${editing ? ' button-primary' : ''}`}
        aria-label={editing ? 'Finish customising' : 'Customise home page'}
        onClick={() => onEditing(!editing)}
      >
        <Icon name={editing ? 'check-lg' : 'gear'} />
      </button>
    </div>
  );
}
