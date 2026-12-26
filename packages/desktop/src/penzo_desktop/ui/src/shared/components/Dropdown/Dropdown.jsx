import { useState } from 'react';
import Icon from '../Icon/Icon.jsx';

/**
 * A button that opens a panel. It closes on Escape or when focus moves away.
 * `children` is given the key handler that each control in the panel needs for Escape.
 */
export default function Dropdown({ label, icon, children, ...button }) {
  const [open, setOpen] = useState(false);
  const onKeyDown = (event) => {
    if (event.key === 'Escape') setOpen(false);
  };
  return (
    <div
      className="dropdown"
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget)) setOpen(false);
      }}
    >
      <button
        type="button"
        {...button}
        aria-expanded={open}
        onKeyDown={onKeyDown}
        onClick={(event) => {
          // Not every webview focuses a clicked button, and closing relies on focus.
          event.currentTarget.focus();
          setOpen(!open);
        }}
      >
        <Icon name={icon} /> {label}
      </button>
      {open && children(onKeyDown)}
    </div>
  );
}
