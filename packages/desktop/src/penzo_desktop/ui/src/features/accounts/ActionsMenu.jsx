import { useState } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';

/**
 * A button that opens a short list of actions. It closes on Escape or when focus moves away.
 *
 * @param {{ label: string, actions: { label: string, icon: string, danger?: boolean, run: () => void }[] }} props
 */
export default function ActionsMenu({ label, actions }) {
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
        className="menu-toggle"
        aria-label={label}
        aria-expanded={open}
        onKeyDown={onKeyDown}
        onClick={(event) => {
          // Not every webview focuses a clicked button, and closing relies on focus.
          event.currentTarget.focus();
          setOpen(!open);
        }}
      >
        <Icon name="three-dots-vertical" />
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
