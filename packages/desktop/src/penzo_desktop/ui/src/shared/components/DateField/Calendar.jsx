import { useEffect, useRef, useState } from 'react';
import {
  MONTHS,
  addDays,
  addMonths,
  inMonth,
  monthDays,
  spoken,
  toDate,
  todayIso,
} from './dates.js';

const WEEKDAYS = ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'];
const STEPS = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 };
const OLDEST_YEARS = 120;

/** A month of days from `min`, if given, up to `max`, with arrow keys to move between them. */
export default function Calendar({ selected, min = '', max, onPick, takeFocus }) {
  // Opens on the chosen day, else today where later days can be picked too.
  const [active, setActive] = useState(selected || [todayIso(), max].sort()[0]);
  const grid = useRef(null);
  const follow = useRef(takeFocus);
  const year = toDate(active).getUTCFullYear();
  const month = toDate(active).getUTCMonth();
  const lastYear = toDate(max).getUTCFullYear();
  const go = (iso) => setActive(iso > max ? max : iso < min ? min : iso);

  // Take the keyboard when opened and on arrow moves, not when a dropdown changes the month.
  useEffect(() => {
    if (follow.current) grid.current.querySelector('[tabindex="0"]').focus();
    follow.current = false;
  }, [active]);

  const onKeyDown = (event) => {
    const page = { PageUp: -1, PageDown: 1 }[event.key];
    if (!STEPS[event.key] && !page) return;
    event.preventDefault();
    follow.current = true;
    go(page ? addMonths(active, page) : addDays(active, STEPS[event.key]));
  };

  return (
    <>
      <div className="calendar-head">
        <button type="button" aria-label="Previous month" onClick={() => go(addMonths(active, -1))}>
          <i className="bi bi-chevron-left" aria-hidden="true" />
        </button>
        <select
          aria-label="Month"
          value={month}
          onChange={(event) => go(inMonth(active, year, Number(event.target.value)))}
        >
          {MONTHS.map((name, index) => (
            <option key={name} value={index}>
              {name.slice(0, 3)}
            </option>
          ))}
        </select>
        <select
          aria-label="Year"
          value={year}
          onChange={(event) => go(inMonth(active, Number(event.target.value), month))}
        >
          {Array.from({ length: OLDEST_YEARS + 1 }, (_, i) => lastYear - i).map((one) => (
            <option key={one} value={one}>
              {one}
            </option>
          ))}
        </select>
        <button type="button" aria-label="Next month" onClick={() => go(addMonths(active, 1))}>
          <i className="bi bi-chevron-right" aria-hidden="true" />
        </button>
      </div>
      {/* The buttons inside take the focus; this only listens for their arrow keys. */}
      {/* eslint-disable-next-line jsx-a11y/no-static-element-interactions */}
      <div className="calendar-grid" ref={grid} onKeyDown={onKeyDown}>
        {WEEKDAYS.map((day) => (
          <span key={day} aria-hidden="true">
            {day}
          </span>
        ))}
        {monthDays(active).map((day, index) =>
          day ? (
            <button
              key={day}
              type="button"
              aria-label={spoken(day)}
              aria-pressed={day === selected}
              tabIndex={day === active ? 0 : -1}
              disabled={day > max || day < min}
              onClick={() => onPick(day)}
            >
              {toDate(day).getUTCDate()}
            </button>
          ) : (
            <span key={`blank-${index}`} />
          ),
        )}
      </div>
    </>
  );
}
