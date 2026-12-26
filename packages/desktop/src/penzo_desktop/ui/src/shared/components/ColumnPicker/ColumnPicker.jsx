import Dropdown from '../Dropdown/Dropdown.jsx';

/** A button that opens tick boxes for which columns to show. */
export default function ColumnPicker({ columns, shown, onChange }) {
  const toggle = (column) =>
    onChange(shown.includes(column) ? shown.filter((c) => c !== column) : [...shown, column]);
  return (
    <Dropdown label="Columns" icon="layout-three-columns">
      {(onKeyDown) => (
        <ul className="dropdown-list" aria-label="Columns to show">
          {columns.map(([column, label]) => (
            <li key={column}>
              {/* Only keeps focus inside, so ticking a box does not close the list; the input does the work. */}
              {/* eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions */}
              <label onMouseDown={(event) => event.preventDefault()}>
                <input
                  type="checkbox"
                  checked={shown.includes(column)}
                  onChange={() => toggle(column)}
                  onKeyDown={onKeyDown}
                />
                {label}
              </label>
            </li>
          ))}
        </ul>
      )}
    </Dropdown>
  );
}
