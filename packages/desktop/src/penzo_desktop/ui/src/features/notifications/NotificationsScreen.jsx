import { useListState } from '../../hooks/useListState.js';
import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import NoMatches from '../../shared/components/NoMatches/NoMatches.jsx';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import { filterNotifications, NO_FILTERS } from './filters.js';
import NotificationFilters from './NotificationFilters.jsx';
import NotificationsTable from './NotificationsTable.jsx';

/** Every notification: the open ones first, then the history. */
export default function NotificationsScreen({
  items,
  unread,
  profile,
  pageSize = 10,
  onOpen,
  onRead,
  onReadAll,
}) {
  const list = useListState(NO_FILTERS, pageSize, null);
  const matches = filterNotifications(items, list.filters);
  return (
    <>
      <PageHeader
        icon="bell"
        title="Notifications"
        summary={unread ? `${unread} unread` : 'You\u2019re all caught up'}
      >
        {unread > 0 && (
          <button type="button" className="button-primary" onClick={onReadAll}>
            <Icon name="check2-all" /> Mark all as read
          </button>
        )}
      </PageHeader>
      {items.length ? (
        <>
          <NotificationsTable
            items={matches}
            sort={list.sort}
            onSort={list.sortBy}
            profile={profile}
            paging={list.paging}
            onOpen={onOpen}
            onRead={onRead}
          >
            <NotificationFilters filters={list.filters} onChange={list.setFilters} />
          </NotificationsTable>
          {matches.length === 0 && (
            <NoMatches
              title="No notifications match."
              hint="Try a different search or filter."
              clearLabel="Clear search and filters"
              onClear={() => list.setFilters(NO_FILTERS)}
            />
          )}
        </>
      ) : (
        <div className="card accounts-empty">
          <EmptyState icon="bell">No notifications yet.</EmptyState>
          <p className="muted">Anything that needs your attention will appear here.</p>
        </div>
      )}
    </>
  );
}
