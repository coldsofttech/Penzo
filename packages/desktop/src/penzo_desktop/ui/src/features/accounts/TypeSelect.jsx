import { useId, useState } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';
import ProBadge from '../../shared/components/ProBadge/ProBadge.jsx';
import { moveIn } from './listKeys.js';
import { ACCOUNT_TYPES, TYPE_ICONS, typeLabel } from './types.js';

/**
 * Picks the account type from a dropdown showing each type's icon, which a native select
 * cannot do. A type with no room is marked as Pro.
 */
export default function TypeSelect({ value, isFree, onChoose }) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);
  const optionId = (type) => `${id}-${type}`;

  const show = () => {
    setActive(ACCOUNT_TYPES.findIndex((option) => option.value === value));
    setOpen(true);
  };
  const pick = (next) => {
    setOpen(false);
    onChoose(next);
  };

  const onKeyDown = (event) => {
    const next = moveIn(event.key, active, ACCOUNT_TYPES.length);
    if (!open) {
      if (next === undefined) return;
      show();
    } else if (next !== undefined) {
      setActive(next);
    } else if (event.key === 'Enter' || event.key === ' ') {
      pick(ACCOUNT_TYPES.at(active).value);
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
        Type
      </label>
      <button
        type="button"
        id={id}
        role="combobox"
        aria-labelledby={`${id}-label`}
        aria-haspopup="listbox"
        aria-controls={`${id}-list`}
        aria-expanded={open}
        aria-activedescendant={open ? optionId(ACCOUNT_TYPES.at(active).value) : undefined}
        onKeyDown={onKeyDown}
        onBlur={() => setOpen(false)}
        onClick={(event) => {
          // Not every webview focuses a clicked button, and closing relies on focus.
          event.currentTarget.focus();
          if (open) setOpen(false);
          else show();
        }}
      >
        <Icon name={TYPE_ICONS.get(value)} />
        <span>{typeLabel(value)}</span>
        <Icon name="chevron-down" />
      </button>
      <ul
        id={`${id}-list`}
        className="listbox"
        role="listbox"
        aria-labelledby={`${id}-label`}
        hidden={!open}
      >
        {ACCOUNT_TYPES.map((option, index) => (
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
            <Icon name={TYPE_ICONS.get(option.value)} />
            <span>{option.label}</span>
            {!isFree(option.value) && <ProBadge />}
          </li>
        ))}
      </ul>
    </div>
  );
}
