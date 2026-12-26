import { useState } from 'react';
import NotificationPopup from './NotificationPopup.jsx';
import RailButton from './RailButton.jsx';

/** The bell: how many notifications there are and a drop-down with the latest few. */
export default function RailNotifications(props) {
  const { items, unread = 0, expanded, current, onOpen, onRefresh, onRead } = props;
  // Where the drop-down goes while it is open: beside the bell, level with its foot.
  const [place, setPlace] = useState(null);
  const go = (view) => {
    setPlace(null);
    onOpen(view);
  };
  return (
    <div
      className="rail-notifications"
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget)) setPlace(null);
      }}
      onKeyDown={(event) => {
        if (event.key === 'Escape') setPlace(null);
      }}
      role="presentation"
    >
      <RailButton
        label={unread ? `Notifications (${unread} unread)` : 'Notifications'}
        text="Notifications"
        icon="bell"
        expanded={expanded}
        current={current}
        onClick={(event) => {
          if (place) {
            setPlace(null);
            return;
          }
          onRefresh?.();
          const bell = event.currentTarget.getBoundingClientRect();
          setPlace({
            left: bell.right + 12,
            bottom: Math.max(window.innerHeight - bell.bottom, 8),
          });
        }}
      />
      {unread > 0 && (
        <span className="rail-badge" aria-hidden="true">
          {unread}
        </span>
      )}
      {place && (
        <NotificationPopup
          items={items}
          unread={unread}
          style={place}
          onOpen={go}
          onRead={onRead}
        />
      )}
    </div>
  );
}
