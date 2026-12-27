import NotificationPopup from './NotificationPopup.jsx';
import RailButton from './RailButton.jsx';
import useRailPopup from './useRailPopup.js';

/** The bell: how many notifications there are and a drop-down with the latest few. */
export default function RailNotifications(props) {
  const { items, unread = 0, expanded, current, onOpen, onRefresh, onRead } = props;
  const { place, toggle, close, containerProps } = useRailPopup();
  const go = (view) => {
    close();
    onOpen(view);
  };
  return (
    <div className="rail-notifications" {...containerProps}>
      <RailButton
        label={unread ? `Notifications (${unread} unread)` : 'Notifications'}
        text="Notifications"
        icon="bell"
        expanded={expanded}
        current={current}
        onClick={(event) => {
          if (toggle(event)) onRefresh?.();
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
