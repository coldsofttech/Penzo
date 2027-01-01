import Dropdown from '../Dropdown/Dropdown.jsx';

/**
 * A button that opens tick boxes, one for each `[value, text]` in `options`. The list stays
 * open while ticking. A value in `fixed` cannot be changed. Other props go to the button.
 */
export default function MultiSelect({
  options,
  chosen,
  onToggle,
  fixed = [],
  listLabel,
  ...button
}) {
  return (
    <Dropdown {...button}>
      {(onKeyDown) => (
        <ul className="dropdown-list" aria-label={listLabel}>
          {options.map(([value, text]) => (
            <li key={value}>
              {/* Only keeps focus inside, so ticking a box does not close the list; the input does the work. */}
              {/* eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions */}
              <label onMouseDown={(event) => event.preventDefault()}>
                <input
                  type="checkbox"
                  checked={chosen.includes(value)}
                  disabled={fixed.includes(value)}
                  onChange={() => onToggle(value)}
                  onKeyDown={onKeyDown}
                />
                {text}
              </label>
            </li>
          ))}
        </ul>
      )}
    </Dropdown>
  );
}
