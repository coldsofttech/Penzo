import ActionsMenu from '../../../shared/components/ActionsMenu/ActionsMenu.jsx';
import { show } from '../../../shared/components/DateField/dates.js';

const period = ({ period_start: start, period_end: end }) =>
  start && end ? `${show(start)} to ${show(end)}` : '—';

/** An account's statements. `actionsOf` says what can be done with one of them. */
export function StatementsTable({ items, actionsOf }) {
  return (
    <table className="accounts-table">
      <thead>
        <tr>
          <th scope="col">File</th>
          <th scope="col">Period</th>
          <th scope="col">Imported</th>
          <th scope="col">Transactions</th>
          <th scope="col">
            <span className="visually-hidden">Actions</span>
          </th>
        </tr>
      </thead>
      <tbody>
        {items.map((item) => {
          const actions = actionsOf(item);
          return (
            <tr key={item.id}>
              <td>{item.file_name}</td>
              <td>{period(item)}</td>
              <td>{show(item.imported_at.slice(0, 10))}</td>
              <td>{item.transactions}</td>
              <td>
                {actions.length > 0 && (
                  <ActionsMenu label={`Actions for ${item.file_name}`} actions={actions} />
                )}
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
