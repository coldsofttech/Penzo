import { useId, useState } from 'react';
import { flushSync } from 'react-dom';
import Icon from '../Icon/Icon.jsx';
import Dropdown from '../Dropdown/Dropdown.jsx';
import { shortcutProps } from '../../shortcuts/shortcuts.js';

/** A group's picked values, whether it takes one or several. */
const chosen = (value) => (Array.isArray(value) ? value : value ? [value] : []);

/** `values` with one added or removed; the empty "any" option clears them all. */
const toggled = (values, value) => {
  if (!value) return [];
  return values.includes(value) ? values.filter((one) => one !== value) : [...values, value];
};

/**
 * One button for every filter, each with a sub-menu of its values.
 *
 * @param {{ groups: [string, string, { value: string, label: string }[]][] }} props
 * Each group is its name in `filters`, its label and its options; the first option means any.
 * A group whose value is an array takes several options at once.
 * `extra` holds controls that are not a list of values, and `extraInUse` says how many are set.
 */
export default function FilterMenu(props) {
  const { groups, filters, onChange, onClear, extra, extraInUse = 0 } = props;
  const id = useId();
  const [openGroup, setOpenGroup] = useState(null);
  const inUse =
    extraInUse + groups.filter(([name]) => chosen(Reflect.get(filters, name)).length).length;
  // → opens a group's sub-menu and moves into it; ← closes it and moves back; Enter picks a value.
  const sideways = (event, name) => {
    const { key, altKey, ctrlKey, currentTarget } = event;
    // A radio or checkbox answers only to Space by itself.
    if (key === 'Enter' && currentTarget.type !== 'button') {
      event.preventDefault();
      currentTarget.click();
      return;
    }
    if (altKey || ctrlKey || (key !== 'ArrowLeft' && key !== 'ArrowRight')) return;
    // Also stops a radio from changing its value.
    event.preventDefault();
    const row = currentTarget.closest('.filter-menu > li');
    if (key === 'ArrowLeft') {
      row.querySelector('button').focus();
      setOpenGroup(null);
    } else if (currentTarget.type === 'button') {
      flushSync(() => setOpenGroup(name));
      row.querySelector('input')?.focus();
    }
  };
  return (
    <Dropdown
      label={inUse ? `Filters (${inUse})` : 'Filters'}
      icon="funnel"
      {...shortcutProps('filter')}
    >
      {(onKeyDown) => (
        <ul className="dropdown-list filter-menu" aria-label="Filters">
          {groups.map(([name, label, options]) => {
            const value = Reflect.get(filters, name);
            const several = Array.isArray(value);
            const picked = chosen(value);
            const open = openGroup === name;
            return (
              <li key={name}>
                <button
                  type="button"
                  className="filter-group"
                  aria-expanded={open}
                  onKeyDown={(event) => {
                    onKeyDown(event);
                    sideways(event, name);
                  }}
                  onClick={(event) => {
                    event.currentTarget.focus();
                    setOpenGroup(open ? null : name);
                  }}
                >
                  <span>{label}</span>
                  <small>
                    {options
                      .filter((option) => picked.includes(option.value))
                      .map((option) => option.label)
                      .join(', ')}
                  </small>
                  <Icon name="chevron-right" />
                </button>
                {open && (
                  <ul className="dropdown-list filter-values" aria-label={label}>
                    {options.map((option) => (
                      <li key={option.value}>
                        {/* Only keeps focus inside, so picking a value does not close the menu; the input does the work. */}
                        {/* eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions */}
                        <label onMouseDown={(event) => event.preventDefault()}>
                          <input
                            type={several ? 'checkbox' : 'radio'}
                            name={`${id}-${name}`}
                            checked={option.value ? picked.includes(option.value) : !picked.length}
                            onChange={() =>
                              onChange(name, several ? toggled(value, option.value) : option.value)
                            }
                            onKeyDown={(event) => {
                              onKeyDown(event);
                              sideways(event, name);
                            }}
                          />
                          {option.label}
                        </label>
                      </li>
                    ))}
                  </ul>
                )}
              </li>
            );
          })}
          {extra && <li className="filter-extra">{extra}</li>}
          {inUse > 0 && (
            <li>
              <button type="button" className="filter-group" onClick={onClear}>
                <Icon name="x-lg" /> Clear filters
              </button>
            </li>
          )}
        </ul>
      )}
    </Dropdown>
  );
}
