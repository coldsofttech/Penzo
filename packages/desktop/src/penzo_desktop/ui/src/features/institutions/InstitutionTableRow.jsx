import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import PrivateNote from '../../shared/components/PrivateNote/PrivateNote.jsx';
import institutionActions from './institutionActions.js';
import { kindIcon } from './types.js';

/** One institution as a table row, with its actions. */
export default function InstitutionTableRow({ institution, values, columns, ...on }) {
  return (
    // A mouse shortcut: the name is the button that keyboard and screen reader users press.
    <tr
      onClick={(event) => {
        if (!event.target.closest('button, .menu')) on.onView();
      }}
    >
      <th scope="row">
        <div className="accounts-table-name">
          <span className="account-icon">
            <Icon name={kindIcon(institution.kind)} />
          </span>
          <span className="account-text">
            <button type="button" className="account-open" onClick={on.onView}>
              <strong>{institution.name}</strong>
            </button>
            <PrivateNote item={institution} />
          </span>
        </div>
      </th>
      {columns.map(([column]) => (
        <td key={column}>{Reflect.get(values, column)}</td>
      ))}
      <td>
        {/* A system entry cannot be changed. */}
        {institution.custom && on.onEdit && (
          <ActionsMenu label={`Actions for ${institution.name}`} actions={institutionActions(on)} />
        )}
      </td>
    </tr>
  );
}
