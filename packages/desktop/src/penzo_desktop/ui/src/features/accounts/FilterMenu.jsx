import { useId, useState } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';
import Dropdown from './Dropdown.jsx';

/**
 * One button for every filter, each with a sub-menu of its values.
 *
 * @param {{ groups: [string, string, { value: string, label: string }[]][] }} props
 * Each group is its name in `filters`, its label and its options; the first option means any.
 */
export default function FilterMenu({ groups, filters, onChange, onClear }) {
  const id = useId();
  const [openGroup, setOpenGroup] = useState(null);
  const inUse = groups.filter(([name]) => Reflect.get(filters, name)).length;
  return (
    <Dropdown label={inUse ? `Filters (${inUse})` : 'Filters'} icon="funnel">
      {(onKeyDown) => (
        <ul className="dropdown-list filter-menu" aria-label="Filters">
          {groups.map(([name, label, options]) => {
            const value = Reflect.get(filters, name);
            const open = openGroup === name;
            return (
              <li key={name}>
                <button
                  type="button"
                  className="filter-group"
                  aria-expanded={open}
                  onKeyDown={onKeyDown}
                  onClick={(event) => {
                    event.currentTarget.focus();
                    setOpenGroup(open ? null : name);
                  }}
                >
                  <span>{label}</span>
                  <small>{value && options.find((o) => o.value === value)?.label}</small>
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
                            type="radio"
                            name={`${id}-${name}`}
                            checked={value === option.value}
                            onChange={() => onChange(name, option.value)}
                            onKeyDown={onKeyDown}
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
