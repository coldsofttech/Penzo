import { useState } from 'react';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';

const DELETE = 'delete';

/** Asks what happens to a profile's private accounts. Only their number is shown. */
export default function RemoveProfile({ profile, count, others, onRemove, onCancel }) {
  const [choice, setChoice] = useState(others[0]?.id ?? DELETE);
  const options = [
    ...others.map((other) => ({ value: other.id, label: `Transfer to ${other.name}` })),
    { value: DELETE, label: 'Delete them' },
  ];
  const accounts = count === 1 ? '1 account' : `${count} accounts`;

  return (
    <section className="card" aria-label={`Delete ${profile.name}`}>
      <h2>Delete {profile.name}</h2>
      <p>
        {profile.name} has {accounts}. Choose what happens to {count === 1 ? 'it' : 'them'}.
      </p>
      <SelectField label="Accounts" value={choice} onChange={setChoice} options={options} />
      {choice === DELETE && <p>Deleting also removes their statements and transactions.</p>}
      <button
        type="button"
        onClick={() =>
          onRemove(choice === DELETE ? { delete_accounts: true } : { transfer_accounts_to: choice })
        }
      >
        Delete profile
      </button>
      <button type="button" onClick={onCancel}>
        Cancel
      </button>
    </section>
  );
}
