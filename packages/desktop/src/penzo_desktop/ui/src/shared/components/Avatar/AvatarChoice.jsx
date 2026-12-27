import { useId, useState } from 'react';
import Icon from '../Icon/Icon.jsx';
import Avatar from './Avatar.jsx';
import { avatarDetails } from './avatars.js';

/**
 * A large avatar with an edit badge, which opens a dropdown of the avatars to choose from.
 * Avatars in `used` cannot be picked, unless every one is taken.
 */
export default function AvatarChoice({ avatars, value, used, onChange }) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const [, current] = avatarDetails(value);
  const allTaken = avatars.every((avatar) => used?.has(avatar));

  const pick = (avatar) => {
    setOpen(false);
    onChange(avatar);
  };

  return (
    // Only closes the menu on blur or Escape from the buttons inside it.
    // eslint-disable-next-line jsx-a11y/no-static-element-interactions
    <div
      className="avatar-picker"
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget)) setOpen(false);
      }}
      onKeyDown={(event) => {
        if (!open || event.key !== 'Escape') return;
        event.stopPropagation();
        setOpen(false);
      }}
    >
      <button
        type="button"
        className="avatar-trigger"
        aria-label={`Change avatar, now ${current}`}
        aria-controls={id}
        aria-expanded={open}
        onClick={(event) => {
          // Not every webview focuses a clicked button, and closing relies on focus.
          event.currentTarget.focus();
          setOpen(!open);
        }}
      >
        <Avatar name={value} />
        <span className="avatar-edit" aria-hidden="true">
          <Icon name="pencil" />
        </span>
      </button>
      {/* Only keeps focus on mouse down; the buttons inside do the work. */}
      {/* eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions */}
      <div
        id={id}
        className="avatar-menu"
        role="group"
        aria-label="Avatar"
        hidden={!open}
        // Keeps focus inside the picker, so a click is not lost to the menu closing first.
        onMouseDown={(event) => event.preventDefault()}
      >
        {avatars.map((avatar) => {
          const [, label] = avatarDetails(avatar);
          const owner = used?.get(avatar);
          const name = owner ? `${label}, used by ${owner}` : label;
          return (
            <button
              key={avatar}
              type="button"
              className={owner ? 'avatar-option is-used' : 'avatar-option'}
              title={name}
              aria-label={name}
              aria-pressed={value === avatar}
              disabled={Boolean(owner) && !allTaken && value !== avatar}
              onClick={() => pick(avatar)}
            >
              <Avatar name={avatar} />
            </button>
          );
        })}
      </div>
    </div>
  );
}
