import DateField from '../../shared/components/DateField/DateField.jsx';
import SegmentedToggle from '../../shared/components/SegmentedToggle/SegmentedToggle.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { MONTH_OPTIONS, yearOptions } from './reportRange.js';

const PERIODS = [
  ['day', 'Day'],
  ['week', 'Week'],
  ['month', 'Month'],
  ['year', 'Year'],
  ['custom', 'Custom'],
];
const FREE = PERIODS.filter(([id]) => id === 'month' || id === 'year');

/**
 * Chooses the period, in one row between `children` and `actions`. Day, week and custom ranges
 * are offered only with Pro,
 * and `only` narrows the choice to the periods it names.
 */
export default function PeriodPicker(props) {
  const { view, onView, choice, thisYear, onChoice, pro, only, children, actions } = props;
  const set = (name) => (value) => onChoice({ ...choice, [name]: value });
  const byDate = view === 'day' || view === 'week';

  return (
    <div className="report-picker">
      {children}
      <SegmentedToggle
        label="Report by"
        options={(pro ? PERIODS : FREE).filter(([id]) => !only || only.includes(id))}
        value={view}
        onChange={onView}
      />
      {actions}
      <div className="report-period">
        {view === 'month' && (
          <SelectField
            label="Month"
            value={choice.month}
            options={MONTH_OPTIONS}
            onChange={set('month')}
          />
        )}
        {(view === 'month' || view === 'year') && (
          <SelectField
            label="Year"
            value={choice.year}
            options={yearOptions(thisYear)}
            onChange={set('year')}
          />
        )}
        {byDate && (
          <DateField
            label={view === 'day' ? 'Day' : 'Any day of the week'}
            value={choice.date}
            onChange={set('date')}
          />
        )}
        {view === 'custom' && (
          <>
            <DateField
              label="From"
              value={choice.date_from}
              max={choice.date_to}
              onChange={set('date_from')}
            />
            <DateField
              label="To"
              value={choice.date_to}
              min={choice.date_from}
              onChange={set('date_to')}
            />
          </>
        )}
      </div>
    </div>
  );
}
