import { useContext, useState, useSyncExternalStore } from 'react';
import { foundFeed, subscribeFeed } from '../../../api/feed/index.js';
import EmptyState from '../../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import Skeleton from '../../../shared/components/Skeleton/Skeleton.jsx';
import { HomeContext } from '../HomeContext.js';
import { useAccounts } from '../useAccounts.js';
import Widget from '../Widget.jsx';
import { noticeList } from './noticeList.js';
import NotificationsSettings from './NotificationsSettings.jsx';

/** What Penzo has to tell the profile; choosing one opens the page that deals with it. */
export default function NotificationsWidget({ settings, admin, onChange }) {
  const { notices, onRead, onOpen } = useContext(HomeContext);
  const feed = useSyncExternalStore(subscribeFeed, foundFeed);
  const { accounts, error } = useAccounts(false);
  const [editing, setEditing] = useState(false);
  const items = accounts
    ? noticeList({ notices, onRead, accounts, feed: admin ? feed : null })
    : null;

  let body;
  if (error) body = <ErrorBanner message={error} />;
  else if (!items) body = <Skeleton />;
  else if (!items.length) body = <EmptyState icon="check-circle">You’re all caught up.</EmptyState>;
  else if (settings.size === 'square') {
    body = (
      <button type="button" className="notice-count" onClick={() => onOpen('notifications')}>
        <strong>{items.length}</strong> to look at
      </button>
    );
  } else {
    body = (
      <ul className="widget-list">
        {items.slice(0, settings.count).map((item) => (
          <li key={item.id}>
            <button
              type="button"
              className="widget-row"
              onClick={() => {
                item.onOpen?.();
                onOpen(item.view);
              }}
            >
              <span className="account-icon">
                <Icon name={item.icon} />
              </span>
              <span>
                <strong>{item.title}</strong>
                <small className="muted">{item.text}</small>
              </span>
              <Icon name="chevron-right" />
            </button>
          </li>
        ))}
      </ul>
    );
  }

  return (
    <Widget
      icon="bell"
      title="Notifications"
      className={`size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      {body}
      {editing && (
        <NotificationsSettings {...{ settings, onChange }} onClose={() => setEditing(false)} />
      )}
    </Widget>
  );
}
