import { useState } from 'react';
import Icon from '../Icon/Icon.jsx';

/**
 * A button that opens a short list of actions. It closes on Escape or when focus moves away.
 * With `text` the button shows it, after `icon`; otherwise it is three dots.
 *
 * @param {{ label: string, text?: string, icon?: string, disabled?: boolean, actions: { label: string, icon: string, danger?: boolean, run: () => void }[] }} props
 */
export default function ActionsMenu({
  label,
  text,
  icon = 'three-dots-vertical',
  disabled,
  actions,
}) {
  const [open, setOpen] = useState(false);
  const onKeyDown = (event) => {
    if (event.key === 'Escape') setOpen(false);
  };
  return (
    <div
      className="menu"
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget)) setOpen(false);
      }}
    >
      <button
        type="button"
        className={text ? 'menu-button' : 'menu-toggle'}
        disabled={disabled}
        aria-label={label}
        aria-expanded={open}
        onKeyDown={onKeyDown}
        onClick={(event) => {
          // Not every webview focuses a clicked button, and closing relies on focus.
          event.currentTarget.focus();
          setOpen(!open);
        }}
      >
        <Icon name={icon} />
        {text && ` ${text}`}
      </button>
      {open && (
        <ul className="menu-list">
          {actions.map((action) => (
            <li key={action.label}>
              <button
                type="button"
                className={action.danger ? 'is-danger' : undefined}
                onKeyDown={onKeyDown}
                onMouseDown={(event) => event.preventDefault()}
                onClick={() => {
                  setOpen(false);
                  action.run();
                }}
              >
                <Icon name={action.icon} /> {action.label}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
