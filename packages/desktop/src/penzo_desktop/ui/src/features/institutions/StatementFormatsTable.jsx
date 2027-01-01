import Icon from '../../shared/components/Icon/Icon.jsx';
import { TYPE_ICONS } from '../accounts/types.js';
import {
  formatBank,
  formatColumnNames,
  formatFileType,
  formatType,
} from '../../shared/statementFormats.js';

/** The saved formats as rows, each with rename and delete. */
export default function StatementFormatsTable({ formats, onRename, onDelete }) {
  const button = (icon, label, onClick, className) => (
    <button type="button" className={className} aria-label={label} title={label} onClick={onClick}>
      <Icon name={icon} />
    </button>
  );
  return (
    <table className="accounts-table formats-table">
      <thead>
        <tr>
          {['Name', 'Bank or company', 'Account type', 'File type', 'Columns'].map((heading) => (
            <th key={heading}>{heading}</th>
          ))}
          <th>
            <span className="accounts-table-hidden">Actions</span>
          </th>
        </tr>
      </thead>
      <tbody>
        {formats.map((format) => (
          <tr key={format.id}>
            <th scope="row">{format.name}</th>
            <td>
              <span className="accounts-table-name">
                <span className="account-icon">
                  <Icon name="bank" />
                </span>
                {formatBank(format)}
              </span>
            </td>
            <td>
              <span className="accounts-table-name">
                <span className="account-icon">
                  <Icon name={TYPE_ICONS.get(format.account_type) ?? 'folder'} />
                </span>
                {formatType(format)}
              </span>
            </td>
            <td>{formatFileType(format)}</td>
            <td>
              <ul className="column-chips">
                {formatColumnNames(format.mapping).map((column, position) => (
                  <li key={`${position}-${column}`}>{column}</li>
                ))}
              </ul>
            </td>
            <td className="row-actions">
              {button('pencil', `Rename ${format.name}`, () => onRename(format))}
              {button('trash3', `Delete ${format.name}`, () => onDelete(format), 'is-danger')}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
