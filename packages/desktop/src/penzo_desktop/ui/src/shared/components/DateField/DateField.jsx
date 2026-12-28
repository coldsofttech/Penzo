import { useEffect, useRef, useState } from 'react';
import { useFitPopup } from '../../../hooks/useFitPopup.js';
import Field from '../Field/Field.jsx';
import Calendar from './Calendar.jsx';
import { parse, show, todayIso } from './dates.js';

const WRONG = 'Enter a date as dd/mm/yyyy, not in the future.';

/** A date that is typed or picked; `value` and `onChange` use `yyyy-mm-dd`. */
export default function DateField({ value, onChange, ...props }) {
  const [text, setText] = useState('');
  // How the calendar was opened: from its button, from the text box, or not at all.
  const [open, setOpen] = useState(null);
  const input = useRef(null);
  const toggle = useRef(null);
  const popup = useRef(null);
  const max = todayIso();
  useFitPopup(open, () => [popup.current.parentElement, popup.current.querySelector('.calendar')]);
  const shown = value ? show(value) : parse(text) ? '' : text;

  useEffect(() => {
    input.current.setCustomValidity(shown && !value ? WRONG : '');
  }, [shown, value]);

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

  const type = (next) => {
    setText(next);
    const iso = parse(next);
    onChange(iso <= max ? iso : '');
  };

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
              max={max}
              takeFocus={open === 'button'}
              onPick={(day) => {
                setText(show(day));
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
