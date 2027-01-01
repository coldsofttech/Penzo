import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import AdminBadge from '../../shared/components/AdminBadge/AdminBadge.jsx';
import Avatar from '../../shared/components/Avatar/Avatar.jsx';
import profileActions from './profileActions.js';

/** One profile as a table row, with its actions. */
export default function ProfileRow({ profile, values, columns, isAdmin, ...on }) {
  const actions = profileActions(profile, isAdmin, on);
  const name = <strong>{values.name}</strong>;
  return (
    // A mouse shortcut: the name is the button that keyboard and screen reader users press.
    <tr
      onClick={(event) => {
        if (!event.target.closest('button, .menu')) on.onView();
      }}
    >
      <th scope="row">
        <div className="accounts-table-name">
          <Avatar name={profile.avatar} />
          <span className="account-text">
            <button type="button" className="account-open" onClick={on.onView}>
              {name}
            </button>
          </span>
          {isAdmin && <AdminBadge />}
        </div>
      </th>
      {columns.map(([column]) => (
        <td key={column}>{Reflect.get(values, column)}</td>
      ))}
      <td>
        {actions.length > 0 && (
          <ActionsMenu label={`Actions for ${values.name}`} actions={actions} />
        )}
      </td>
    </tr>
  );
}
