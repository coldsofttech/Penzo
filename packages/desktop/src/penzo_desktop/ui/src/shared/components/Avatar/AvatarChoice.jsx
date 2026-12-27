import { useId, useState } from 'react';
import { listLockedAvatars, listPremiumAvatars } from '../../../api/profiles/index.js';
import { useLoaded } from '../../../hooks/useLoaded.js';
import Icon from '../Icon/Icon.jsx';
import ProBadge from '../ProBadge/ProBadge.jsx';
import Avatar from './Avatar.jsx';
import { avatarDetails } from './avatars.js';

const NONE = [];

/**
 * A large avatar with an edit badge, which opens a dropdown of the avatars to choose from.
 * Avatars in `used` cannot be picked, unless every one is taken; nor ones that need Pro.
 */
export default function AvatarChoice({ avatars, value, used, onChange }) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const [, current] = avatarDetails(value);
  const { value: locked } = useLoaded(listLockedAvatars, NONE);
  // Null until loaded, so the note does not flash up first.
  const { value: premium } = useLoaded(listPremiumAvatars, null);
  const allTaken = avatars
    .filter((avatar) => !locked.includes(avatar))
    .every((avatar) => used?.has(avatar));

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
          const pro = locked.includes(avatar);
          const taken = owner ? `${label}, used by ${owner}` : label;
          const name = pro ? `${label}, needs Pro` : taken;
          return (
            <button
              key={avatar}
              type="button"
              className={owner ? 'avatar-option is-used' : 'avatar-option'}
              title={name}
              aria-label={name}
              aria-pressed={value === avatar}
              disabled={value !== avatar && (pro || (Boolean(owner) && !allTaken))}
              onClick={() => pick(avatar)}
            >
              <Avatar name={avatar} />
              {pro && <ProBadge />}
            </button>
          );
        })}
        {premium?.length === 0 && (
          <p className="avatar-note">
            <ProBadge />
            Pro adds more avatars.
          </p>
        )}
      </div>
    </div>
  );
}
