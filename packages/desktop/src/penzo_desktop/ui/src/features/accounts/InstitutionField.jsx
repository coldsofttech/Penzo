import { useId, useState } from 'react';
import Field from '../../shared/components/Field/Field.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { moveIn } from '../../shared/components/ListSelect/listKeys.js';

/**
 * A text field suggesting known institutions in our own list, as a `datalist` popup cannot be
 * styled. Any other name can be typed.
 */
export default function InstitutionField({ label, required, value, institutions, onChange }) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1);
  const [typing, setTyping] = useState(false);
  const names = institutions.map((institution) => institution.name);
  const typed = value.trim().toLowerCase();
  const known = (text) => names.find((name) => name.toLowerCase() === text.toLowerCase());
  // Reopening a name picked in full shows every institution again, so it can be changed.
  const matches =
    !typing && known(typed) ? names : names.filter((name) => name.toLowerCase().includes(typed));
  const shown = open && matches.length > 0;
  const current = shown ? active : -1;
  const optionId = (index) => `${id}-${index}`;

  const close = () => {
    setOpen(false);
    setActive(-1);
    setTyping(false);
  };
  const pick = (name) => {
    onChange(name);
    close();
  };

  const onKeyDown = (event) => {
    // Home and End move the text cursor while nothing is highlighted.
    const arrow = event.key.startsWith('Arrow');
    const next = arrow || current >= 0 ? moveIn(event.key, current, matches.length) : undefined;
    if (next !== undefined) {
      setOpen(true);
      setActive(next);
      document.getElementById(optionId(next))?.scrollIntoView?.({ block: 'nearest' });
    } else if (event.key === 'Enter' && current >= 0) {
      pick(matches.at(current));
    } else if (event.key === 'Escape' && shown) {
      close();
      event.stopPropagation();
    } else {
      return;
    }
    event.preventDefault();
  };

  return (
    <Field
      label={label}
      required={required}
      value={value}
      onChange={(next) => {
        // A known institution typed in any case takes our spelling of it.
        onChange(known(next) ?? next);
        setTyping(true);
        setOpen(true);
        setActive(-1);
      }}
      maxLength={60}
      role="combobox"
      autoComplete="off"
      aria-autocomplete="list"
      aria-controls={`${id}-list`}
      aria-expanded={shown}
      aria-activedescendant={current >= 0 ? optionId(current) : undefined}
      onClick={() => setOpen(true)}
      onBlur={close}
      onKeyDown={onKeyDown}
    >
      <span className="combo-arrow" aria-hidden="true">
        <Icon name="chevron-down" />
      </span>
      <ul
        id={`${id}-list`}
        className="listbox"
        role="listbox"
        aria-label="Banks & companies"
        hidden={!shown}
      >
        {matches.map((name, index) => (
          <li
            key={name}
            id={optionId(index)}
            role="option"
            aria-selected={name === value}
            className={index === current ? 'is-active' : undefined}
            onMouseEnter={() => setActive(index)}
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => pick(name)}
            onKeyDown={onKeyDown}
          >
            {name}
          </li>
        ))}
      </ul>
    </Field>
  );
}
