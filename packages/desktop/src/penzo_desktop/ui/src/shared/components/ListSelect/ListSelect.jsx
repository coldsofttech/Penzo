import { useId, useState } from 'react';
import Icon from '../Icon/Icon.jsx';
import ProBadge from '../ProBadge/ProBadge.jsx';
import { moveIn } from './listKeys.js';

/**
 * A dropdown that can show an icon and the Pro badge beside an option, which a native select
 * cannot do. `options` are `{ value, label, icon?, pro? }`.
 */
export default function ListSelect({ label, value, options, onChoose }) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);
  const optionId = (choice) => `${id}-${choice}`;
  const chosen = options.find((option) => option.value === value);

  const show = () => {
    setActive(options.findIndex((option) => option.value === value));
    setOpen(true);
  };
  const pick = (next) => {
    setOpen(false);
    onChoose(next);
  };

  const onKeyDown = (event) => {
    const next = moveIn(event.key, active, options.length);
    if (!open) {
      if (next === undefined) return;
      show();
    } else if (next !== undefined) {
      setActive(next);
    } else if (event.key === 'Enter' || event.key === ' ') {
      pick(options.at(active).value);
    } else if (event.key === 'Escape') {
      setOpen(false);
      event.stopPropagation();
    } else {
      return;
    }
    event.preventDefault();
  };

  return (
    <div className="field type-select">
      <label id={`${id}-label`} htmlFor={id}>
        {label}
      </label>
      <button
        type="button"
        id={id}
        role="combobox"
        aria-labelledby={`${id}-label`}
        aria-haspopup="listbox"
        aria-controls={`${id}-list`}
        aria-expanded={open}
        aria-activedescendant={open ? optionId(options.at(active).value) : undefined}
        onKeyDown={onKeyDown}
        onBlur={() => setOpen(false)}
        onClick={(event) => {
          // Not every webview focuses a clicked button, and closing relies on focus.
          event.currentTarget.focus();
          if (open) setOpen(false);
          else show();
        }}
      >
        {chosen?.icon && <Icon name={chosen.icon} />}
        <span>{chosen?.label}</span>
        <Icon name="chevron-down" />
      </button>
      <ul
        id={`${id}-list`}
        className="listbox"
        role="listbox"
        aria-labelledby={`${id}-label`}
        hidden={!open}
      >
        {options.map((option, index) => (
          <li
            key={option.value}
            id={optionId(option.value)}
            role="option"
            aria-selected={value === option.value}
            className={index === active ? 'is-active' : undefined}
            onMouseEnter={() => setActive(index)}
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => pick(option.value)}
            onKeyDown={onKeyDown}
          >
            {option.icon && <Icon name={option.icon} />}
            <span>{option.label}</span>
            {option.pro && <ProBadge />}
          </li>
        ))}
      </ul>
    </div>
  );
}
