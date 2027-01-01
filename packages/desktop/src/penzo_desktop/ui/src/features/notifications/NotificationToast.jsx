import { useEffect, useState } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';

const SHOWN_FOR = 8_000;

/** Says at the bottom right that something arrived, then goes away unless it is being read. */
export default function NotificationToast({ arrived, onOpen, onRead, onClose }) {
  // The pointer or the keyboard is on it.
  const [held, setHeld] = useState(false);

  useEffect(() => {
    if (!arrived.length || held) return undefined;
    const timer = setTimeout(onClose, SHOWN_FOR);
    return () => clearTimeout(timer);
  }, [arrived, held, onClose]);

  const close = () => {
    setHeld(false);
    onClose();
  };

  // Always there, so a screen reader hears what is put into it.
  return (
    <div
      className="toast-area"
      role="status"
      onMouseEnter={() => setHeld(true)}
      onMouseLeave={() => setHeld(false)}
      onFocus={() => setHeld(true)}
      onBlur={() => setHeld(false)}
    >
      {arrived.length > 0 && (
        <Toast arrived={arrived} held={held} onOpen={onOpen} onRead={onRead} onClose={close} />
      )}
    </div>
  );
}

function Toast({ arrived, held, onOpen, onRead, onClose }) {
  const [first] = arrived;
  const single = arrived.length === 1;
  return (
    <div className="toast">
      <header>
        <span className="account-icon">
          <Icon name={single ? first.icon : 'bell'} />
        </span>
        <span className="toast-kind">{single ? first.type : 'Notifications'}</span>
        <small>Just now</small>
        <button type="button" className="toast-close" aria-label="Close" onClick={onClose}>
          <Icon name="x-lg" />
        </button>
      </header>
      <strong>{single ? first.title : `${arrived.length} new notifications`}</strong>
      <p>{single ? first.text : first.title}</p>
      <footer>
        <button
          type="button"
          className="button-primary"
          onClick={() => {
            onClose();
            if (single) onRead?.(first.id);
            onOpen(single ? (first.action?.view ?? 'notifications') : 'notifications');
          }}
        >
          {single ? (first.action?.label ?? 'View') : 'See all'} <Icon name="arrow-right" />
        </button>
      </footer>
      {/* How long is left; it fills again when the pointer leaves. */}
      <span className={held ? 'toast-timer toast-timer--held' : 'toast-timer'} aria-hidden="true" />
    </div>
  );
}
