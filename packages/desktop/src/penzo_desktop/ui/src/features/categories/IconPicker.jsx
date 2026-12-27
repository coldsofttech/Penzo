import { useId, useState } from 'react';
import { getIcons } from '../../api/categories/index.js';
import { useLoaded } from '../../hooks/useLoaded.js';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { moveIn } from '../../shared/components/ListSelect/listKeys.js';
import ProBadge from '../../shared/components/ProBadge/ProBadge.jsx';
import { searchIcons } from './searchIcons.js';

const SHOWN = 96;
const NONE = [];

/** A searchable dropdown of icons. Ones that need Pro are shown but cannot be picked. */
export default function IconPicker({ value, onChange }) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [active, setActive] = useState(-1);
  const { value: icons, error } = useLoaded(getIcons, NONE);
  const found = open ? searchIcons(icons, query) : NONE;
  const matches = found.slice(0, SHOWN);
  // Only once the icons have loaded, so an empty list is not mistaken for no match.
  const nothing = open && icons.length > 0 && found.length === 0;
  const freeOnly = icons.length > 0 && !icons.some((icon) => icon.premium);
  const optionId = (index) => `${id}-${index}`;
  const usable = ({ name, locked }) => !locked || name === value;

  const close = () => {
    setOpen(false);
    setQuery('');
    setActive(-1);
  };
  const pick = (icon) => {
    if (!usable(icon)) return;
    onChange(icon.name);
    close();
  };

  const onKeyDown = (event) => {
    const arrow = event.key.startsWith('Arrow') && /Up|Down/.test(event.key);
    const next = arrow ? moveIn(event.key, active, matches.length) : undefined;
    if (arrow && !open) {
      setOpen(true);
    } else if (next !== undefined) {
      setActive(next);
      document.getElementById(optionId(next))?.scrollIntoView?.({ block: 'nearest' });
    } else if (event.key === 'Enter' && open) {
      // Enter picks the highlighted icon, or the best match, without saving the form.
      const icon = matches.at(Math.max(active, 0));
      if (icon) pick(icon);
    } else if (event.key === 'Escape' && open) {
      // Closes the dropdown only, leaving the dialog around it open.
      close();
      event.stopPropagation();
    } else {
      return;
    }
    event.preventDefault();
  };

  return (
    <div className="icon-picker">
      {error && <ErrorBanner message={error} />}
      <Icon name={value} />
      <input
        role="combobox"
        aria-label="Icon"
        aria-autocomplete="list"
        aria-controls={`${id}-list`}
        aria-expanded={open}
        aria-activedescendant={open && active >= 0 ? optionId(active) : undefined}
        autoComplete="off"
        value={open ? query : value}
        placeholder="Search icons"
        onChange={(event) => {
          setQuery(event.target.value);
          setOpen(true);
          setActive(-1);
        }}
        onClick={() => setOpen(true)}
        onBlur={close}
        onKeyDown={onKeyDown}
      />
      <span className="combo-arrow" aria-hidden="true">
        <Icon name={open ? 'chevron-up' : 'chevron-down'} />
      </span>
      <ul
        id={`${id}-list`}
        className="listbox"
        role="listbox"
        aria-label="Icons"
        hidden={!open || nothing}
      >
        {matches.map((icon, index) => (
          <li
            key={icon.name}
            id={optionId(index)}
            role="option"
            aria-selected={icon.name === value}
            aria-disabled={!usable(icon)}
            className={index === active ? 'is-active' : undefined}
            onMouseEnter={() => setActive(index)}
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => pick(icon)}
            onKeyDown={onKeyDown}
          >
            <Icon name={icon.name} />
            <span>{icon.name}</span>
            {icon.locked && <ProBadge />}
          </li>
        ))}
        {freeOnly && (
          <li role="presentation" className="icon-more">
            <ProBadge />
            Pro adds more icons.
          </li>
        )}
        {found.length > SHOWN && (
          <li role="presentation" className="icon-more">
            <Icon name="search" />
            Showing {SHOWN} of {found.length} icons. Type to find more.
          </li>
        )}
      </ul>
      {/* Always present, so screen readers announce the message when it appears. */}
      <div role="status">
        {nothing && (
          <p className="listbox icon-none">
            <Icon name="search" />
            No icons match “{query.trim()}”. Try another word, such as food or travel.
          </p>
        )}
      </div>
    </div>
  );
}
