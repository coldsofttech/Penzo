import { useEffect, useRef, useState } from 'react';
import { useFitPopup } from '../../../hooks/useFitPopup.js';
import Field from '../Field/Field.jsx';
import Calendar from './Calendar.jsx';
import { mask, parse, show, todayIso } from './dates.js';

const WRONG = 'Enter a date as dd/mm/yyyy, not in the future.';
const OUTSIDE = 'Enter a date as dd/mm/yyyy, within the range.';
// How far ahead a date is taken where later than today is allowed.
const YEARS_AHEAD = 40;

/**
 * A date that is typed or picked; `value`, `onChange`, `min` and `max` use `yyyy-mm-dd`.
 * No date after today is taken unless `future` is set, nor one outside `min` and `max`.
 */
export default function DateField(given) {
  const { value, onChange, min = '', max: latest, future = false, ...props } = given;
  // What was typed but not taken: part of a date, or one that is not allowed.
  const [text, setText] = useState('');
  // How the calendar was opened: from its button, from the text box, or not at all.
  const [open, setOpen] = useState(null);
  const input = useRef(null);
  const toggle = useRef(null);
  const popup = useRef(null);
  const today = todayIso();
  const ahead = `${Number(today.slice(0, 4)) + YEARS_AHEAD}-12-31`;
  const limit = future ? ahead : today;
  const max = latest && latest < limit ? latest : limit;
  const fits = (iso) => iso !== '' && iso >= min && iso <= max;
  useFitPopup(open, () => [popup.current.parentElement, popup.current.querySelector('.calendar')]);
  const shown = value ? show(value) : text;

  useEffect(() => {
    const wrong = min || max !== today ? OUTSIDE : WRONG;
    input.current.setCustomValidity(shown && !value ? wrong : '');
  }, [shown, value, min, max, today]);

  useEffect(() => {
    if (!open) return undefined;
    const outside = (event) => {
      if (!popup.current.contains(event.target)) setOpen(null);
    };
    document.addEventListener('pointerdown', outside);
    return () => document.removeEventListener('pointerdown', outside);
  }, [open]);

  const close = () => {
    setOpen(null);
    toggle.current.focus();
  };

  const type = (typed) => {
    const next = mask(typed, shown);
    const iso = parse(next);
    setText(fits(iso) ? '' : next);
    onChange(fits(iso) ? iso : '');
  };

  // A date refused before is taken once `min` or `max` moves to allow it.
  if (value && text) setText('');
  useEffect(() => {
    if (!value && fits(parse(text))) onChange(parse(text));
  });

  return (
    <Field
      {...props}
      inputRef={input}
      type="text"
      placeholder="dd/mm/yyyy"
      autoComplete="off"
      value={shown}
      onChange={type}
      // Focus stays in the box, so the date can still be typed with the calendar open.
      onClick={() => setOpen('field')}
      onKeyDown={(event) => {
        if (event.key === 'Escape' || event.key === 'Tab') setOpen(null);
      }}
    >
      {/* Escape bubbles up from whatever has the focus inside. */}
      {/* eslint-disable-next-line jsx-a11y/no-static-element-interactions */}
      <span ref={popup} onKeyDown={(event) => event.key === 'Escape' && close()}>
        <button
          ref={toggle}
          type="button"
          className="field-toggle"
          aria-label="Open calendar"
          aria-expanded={Boolean(open)}
          onClick={() => setOpen(open ? null : 'button')}
        >
          <i className="bi bi-calendar3" aria-hidden="true" />
        </button>
        {open && (
          <div className="calendar" role="dialog" aria-label="Choose a date">
            <Calendar
              selected={value}
              min={min}
              max={max}
              takeFocus={open === 'button'}
              onPick={(day) => {
                setText('');
                onChange(day);
                close();
              }}
            />
          </div>
        )}
      </span>
    </Field>
  );
}
