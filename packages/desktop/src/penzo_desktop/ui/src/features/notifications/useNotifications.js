import { useCallback, useEffect, useRef, useState } from 'react';
import {
  listNotifications,
  markAllNotificationsRead,
  markNotificationRead,
} from '../../api/notifications/index.js';
import { EXPORT_FINISHED } from '../../shared/exports.js';
import { described } from './kinds.js';

const NONE = [];
// How often the open window looks for something new.
const CHECK_EVERY = 15_000;

/**
 * The signed-in profile's notifications. Read again on a timer, whenever `visit` changes and on
 * `refresh`. `arrived` holds unread ones that turned up since the first reading, until `dismiss`.
 */
export function useNotifications(profile, visit) {
  const [items, setItems] = useState(NONE);
  const [arrived, setArrived] = useState(NONE);
  // The ids already known; null until the first reading, which is not news.
  const seen = useRef(null);

  const refresh = useCallback(() => {
    if (!profile) return;
    // Not being able to read them only means the bell stays as it was.
    listNotifications()
      .then((list) => {
        const next = list.map(described);
        const fresh = seen.current
          ? next.filter((item) => !item.read && !item.resolved && !seen.current.has(item.id))
          : NONE;
        seen.current = new Set(next.map((item) => item.id));
        setItems(next);
        if (fresh.length) setArrived(fresh);
      })
      .catch(() => {});
  }, [profile]);

  useEffect(() => {
    refresh();
  }, [refresh, visit]);

  useEffect(() => {
    if (!profile) return undefined;
    const timer = setInterval(refresh, CHECK_EVERY);
    window.addEventListener(EXPORT_FINISHED, refresh);
    return () => {
      clearInterval(timer);
      window.removeEventListener(EXPORT_FINISHED, refresh);
      // What one profile was told is not shown to whoever signs in next.
      seen.current = null;
      setItems(NONE);
      setArrived(NONE);
    };
  }, [profile, refresh]);

  const mark = useCallback(
    (work) =>
      work()
        .then(refresh)
        .catch(() => {}),
    [refresh],
  );
  const read = useCallback((id) => mark(() => markNotificationRead(id)), [mark]);
  const readAll = useCallback(() => mark(markAllNotificationsRead), [mark]);
  const dismiss = useCallback(() => setArrived(NONE), []);

  return {
    items,
    arrived,
    unread: items.filter((item) => !item.read && !item.resolved).length,
    refresh,
    read,
    readAll,
    dismiss,
  };
}
