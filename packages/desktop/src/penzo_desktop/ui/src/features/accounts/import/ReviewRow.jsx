import DateField from '../../../shared/components/DateField/DateField.jsx';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import { toMinor } from './rows.js';

/** One row to check, edit, leave out or remove. */
export default function ReviewRow({ row, number, exponent, mismatch, onChange, onRemove }) {
  const tone = row.amount.trim().startsWith('-') ? 'amount-out' : 'amount-in';
  const field = (name, label, invalid = false) => (
    <input
      className={name === 'amount' ? tone : undefined}
      type="text"
      aria-label={`${label}, row ${number}`}
      aria-invalid={invalid}
      value={row[name]}
      maxLength={name === 'description' ? 500 : undefined}
      onChange={(event) => onChange({ ...row, [name]: event.target.value })}
    />
  );
  const note =
    row.problem ?? (mismatch ? 'Balance does not add up' : row.duplicate ? 'Already saved' : '');
  // The bank's ID matches a saved transaction, so it is certainly there already.
  const locked = Boolean(row.blocked);
  return (
    <tr
      className={[!row.include && 'is-skipped', mismatch && 'is-mismatch']
        .filter(Boolean)
        .join(' ')}
    >
      <td>
        <input
          type="checkbox"
          aria-label={`Save row ${number}`}
          checked={row.include}
          disabled={locked}
          onChange={(event) => onChange({ ...row, include: event.target.checked })}
        />
      </td>
      <td>
        <DateField
          label={`Date, row ${number}`}
          aria-invalid={row.include && !row.date}
          value={row.date}
          onChange={(date) => onChange({ ...row, date })}
        />
      </td>
      <td>{field('description', 'Description')}</td>
      <td>{field('amount', 'Amount', row.include && toMinor(row.amount, exponent) === null)}</td>
      <td>{note}</td>
      <td>
        <button
          type="button"
          className="import-remove"
          aria-label={`Remove row ${number}`}
          title="Remove"
          onClick={onRemove}
        >
          <Icon name="trash3" />
        </button>
      </td>
    </tr>
  );
}
