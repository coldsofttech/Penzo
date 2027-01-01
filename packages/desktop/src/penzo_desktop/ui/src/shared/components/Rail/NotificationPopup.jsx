import Icon from '../Icon/Icon.jsx';

const LIMIT = 5;

/** The bell's drop-down: the latest few notifications and the way to all of them. */
export default function NotificationPopup({ items, unread, style, onOpen, onRead }) {
  // What has been dealt with is history, which only the full page shows.
  // One with an outcome is over, so it only stays here until it has been read.
  const open = items.filter((item) => !item.resolved && !(item.outcome && item.read));
  return (
    // Keeps focus where it is, as not every webview focuses a clicked button.
    <div
      className="rail-popup"
      style={style}
      role="presentation"
      onMouseDown={(event) => event.preventDefault()}
    >
      <header>
        <strong>Notifications</strong>
        {unread > 0 && <span className="tag">{unread} new</span>}
      </header>
      {open.length ? (
        <ul>
          {open.slice(0, LIMIT).map((item) => (
            <li key={item.id} className={item.read ? undefined : 'notification--unread'}>
              <button
                type="button"
                onClick={() => {
                  if (!item.read) onRead?.(item.id);
                  onOpen(item.action?.view ?? 'notifications');
                }}
              >
                <span className="account-icon">
                  <Icon name={item.icon} />
                </span>
                <span className="rail-popup-text">
                  <strong>{item.title}</strong>
                  <small>{item.text}</small>
                </span>
                <Icon name="chevron-right" />
              </button>
            </li>
          ))}
        </ul>
      ) : (
        <div className="rail-popup-empty">
          <Icon name="check-circle" />
          <p>You&rsquo;re all caught up</p>
        </div>
      )}
      <button type="button" className="rail-popup-more" onClick={() => onOpen('notifications')}>
        See more <Icon name="arrow-right" />
      </button>
    </div>
  );
}
