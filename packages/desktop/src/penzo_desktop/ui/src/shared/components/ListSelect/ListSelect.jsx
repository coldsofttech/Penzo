import { Fragment, useId, useRef, useState } from 'react';
import { useFitPopup } from '../../../hooks/useFitPopup.js';
import Icon from '../Icon/Icon.jsx';
import ProBadge from '../ProBadge/ProBadge.jsx';
import { moveIn } from './listKeys.js';

const visualOf = (option) => option?.visual ?? (option?.icon && <Icon name={option.icon} />);

/**
 * A dropdown that can show an icon and the Pro badge beside an option, which a native select
 * cannot do. `options` are `{ value, label, icon?, visual?, pro?, group? }`,
 * where `visual` is drawn instead of the icon; a heading starts each group. When `searchable`, the list opens
 * with a box that narrows it, and typing on the closed dropdown starts the search.
 * When `addable`, what is typed can be chosen although no option has that name.
 */
export default function ListSelect(props) {
  const { label, value, options, onChoose, placeholder, searchable, addable, required } = props;
  const id = useId();
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);
  const [query, setQuery] = useState('');
  const root = useRef(null);
  useFitPopup(open, () => [
    root.current.querySelector('[role="combobox"]'),
    root.current.querySelector('.listbox'),
  ]);
  const optionId = (choice) => `${id}-${choice}`;
  const chosen = options.find((option) => option.value === value);
  const sought = query.trim().toLowerCase();
  const found = sought
    ? options.filter((option) => option.label.toLowerCase().includes(sought))
    : options;
  const shown =
    addable && sought && !options.some((option) => option.label.toLowerCase() === sought)
      ? [...found, { value: query.trim(), label: `Use "${query.trim()}"`, icon: 'plus-lg' }]
      : found;
  const current = shown.at(active);
  const activeId = open && current ? optionId(current.value) : undefined;

  const show = (typed = '') => {
    const at = options.findIndex((option) => option.value === value);
    setQuery(typed);
    setActive(typed ? 0 : Math.max(0, at));
    setOpen(true);
  };
  const close = () => {
    setOpen(false);
    // The search box goes with the list, so focus returns to the dropdown.
    if (searchable) document.getElementById(id).focus();
  };
  const pick = (next) => {
    close();
    onChoose(next);
  };

  const onKeyDown = (event) => {
    const { key, ctrlKey, metaKey, altKey } = event;
    const typing = event.target.tagName === 'INPUT';
    // In the search box these move the text cursor.
    if (typing && (key === 'Home' || key === 'End')) return;
    const next = moveIn(key, active, shown.length);
    if (!open) {
      if (next !== undefined) show();
      else if (searchable && key.length === 1 && key !== ' ' && !ctrlKey && !metaKey && !altKey)
        show(key);
      else return;
    } else if (next !== undefined) {
      setActive(Math.max(0, next));
      document.getElementById(optionId(shown.at(next)?.value))?.scrollIntoView?.({
        block: 'nearest',
      });
    } else if (key === 'Enter' || (key === ' ' && !typing)) {
      if (current) pick(current.value);
    } else if (key === 'Escape') {
      close();
      event.stopPropagation();
    } else {
      return;
    }
    event.preventDefault();
  };

  const list = (
    <ul
      id={`${id}-list`}
      className={searchable ? 'listbox-options' : 'listbox'}
      role="listbox"
      aria-labelledby={`${id}-label`}
      hidden={!searchable && !open}
    >
      {shown.map((option, index) => (
        <Fragment key={option.value}>
          {option.group && option.group !== shown[index - 1]?.group && (
            <li role="presentation" className="listbox-group">
              {option.group}
            </li>
          )}
          <li
            id={optionId(option.value)}
            role="option"
            aria-selected={value === option.value}
            className={index === active ? 'is-active' : undefined}
            onMouseEnter={() => setActive(index)}
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => pick(option.value)}
            onKeyDown={onKeyDown}
          >
            {visualOf(option)}
            <span>{option.label}</span>
            {option.pro && <ProBadge />}
          </li>
        </Fragment>
      ))}
    </ul>
  );

  return (
    <div
      ref={root}
      className="field type-select"
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget)) setOpen(false);
      }}
    >
      <label id={`${id}-label`} htmlFor={id}>
        {label}
      </label>
      <button
        type="button"
        id={id}
        role="combobox"
        aria-labelledby={`${id}-label`}
        aria-required={required}
        aria-haspopup="listbox"
        aria-controls={`${id}-list`}
        aria-expanded={open}
        aria-activedescendant={searchable ? undefined : activeId}
        onKeyDown={onKeyDown}
        onClick={(event) => {
          // Not every webview focuses a clicked button, and closing relies on focus.
          event.currentTarget.focus();
          if (open) setOpen(false);
          else show();
        }}
      >
        {visualOf(chosen)}
        <span>{chosen?.label ?? placeholder}</span>
        <Icon name="chevron-down" />
      </button>
      {searchable ? (
        // eslint-disable-next-line jsx-a11y/no-static-element-interactions
        <div
          className="listbox listbox--search"
          hidden={!open}
          // Keeps focus in the search box while the list is scrolled or picked from.
          onMouseDown={(event) => event.target.tagName !== 'INPUT' && event.preventDefault()}
        >
          {open && (
            <input
              type="search"
              // Opening the list is a request to search it.
              // eslint-disable-next-line jsx-a11y/no-autofocus
              autoFocus
              autoComplete="off"
              placeholder="Type to search"
              aria-label={`Search ${label}`}
              aria-controls={`${id}-list`}
              aria-activedescendant={activeId}
              value={query}
              onKeyDown={onKeyDown}
              onChange={(event) => {
                setQuery(event.target.value);
                setActive(0);
              }}
            />
          )}
          {list}
          {!shown.length && <p className="muted">No matches</p>}
        </div>
      ) : (
        list
      )}
    </div>
  );
}
