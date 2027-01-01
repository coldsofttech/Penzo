import { useState } from 'react';
import DateField from '../../shared/components/DateField/DateField.jsx';
import { customPeriod, periodFilters } from '../transactions/periods.js';

/**
 * The From and To dates of the page's own period. The page keeps the last complete range
 * until both dates are good again.
 */
export default function CustomRange({ period, onPeriod }) {
  const [dates, setDates] = useState(() => periodFilters(period));
  const set = (name) => (value) => {
    const next = { ...dates, [name]: value };
    setDates(next);
    if (next.date_from && next.date_to) onPeriod(customPeriod(next));
  };

  return (
    <>
      <div className="home-range" role="group" aria-label="Custom period">
        <DateField
          label="From"
          value={dates.date_from}
          max={dates.date_to}
          onChange={set('date_from')}
        />
        <DateField
          label="To"
          value={dates.date_to}
          min={dates.date_from}
          onChange={set('date_to')}
        />
      </div>
      {!(dates.date_from && dates.date_to) && (
        <p className="muted home-range-hint" role="status">
          Enter both dates, with From no later than To.
        </p>
      )}
    </>
  );
}
