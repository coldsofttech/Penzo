import Icon from '../../shared/components/Icon/Icon.jsx';
import { dateTime } from './tableRows.js';

/** One notification as a table row: what it says and what can still be done. */
export default function NotificationTableRow({ row, columns, onOpen, onRead }) {
  const { item, values } = row;
  const cell = (column) => {
    if (column === 'added') return <time dateTime={values.added}>{dateTime(values.added)}</time>;
    if (column === 'details') return values.details;
    return <span className="tag">{Reflect.get(values, column)}</span>;
  };
  return (
    <tr className={item.read ? undefined : 'notification--unread'}>
      <th scope="row">
        <span className="accounts-table-name">
          <span className="account-icon">
            <Icon name={item.icon} />
          </span>
          <strong>{item.title}</strong>
          {!item.read && <span className="accounts-table-hidden">Unread</span>}
        </span>
      </th>
      {columns.map(([column]) => (
        <td key={column}>{cell(column)}</td>
      ))}
      <td className="notification-actions">
        {!item.read && (
          <button type="button" onClick={() => onRead(item.id)}>
            Mark as read
          </button>
        )}
        {item.action && (
          <button
            type="button"
            className="button-primary"
            onClick={() => {
              if (!item.read) onRead(item.id);
              onOpen(item.action.view);
            }}
          >
            {item.action.label}
          </button>
        )}
      </td>
    </tr>
  );
}
