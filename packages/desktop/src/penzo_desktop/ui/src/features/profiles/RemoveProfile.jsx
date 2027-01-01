import { useState } from 'react';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';

const TRANSFER = 'transfer';
const DELETE = 'delete';

/** One outcome, as a card. `children` are shown under it while it is the one picked. */
function Choice({ value, picked, onPick, title, note, children }) {
  const selected = picked === value;
  return (
    <div className={selected ? 'choice-card choice-card--on' : 'choice-card'}>
      <label>
        <input
          type="radio"
          name="accounts"
          value={value}
          checked={selected}
          onChange={() => onPick(value)}
        />
        <strong>{title}</strong>
        <small>{note}</small>
      </label>
      {selected && children}
    </div>
  );
}

/**
 * Asks what happens to a profile's private accounts. Only their number is shown. They go to the
 * admin unless another profile, or deleting them, is picked.
 */
export default function RemoveProfile({ profile, count, others, adminId, onRemove, onCancel }) {
  const admin = others.find((other) => other.id === adminId) ?? others[0];
  const [choice, setChoice] = useState(admin ? TRANSFER : DELETE);
  const [target, setTarget] = useState(admin?.id);
  const one = count === 1;
  const them = one ? 'the account' : 'the accounts';

  return (
    <ConfirmDialog
      title={`Delete ${profile.name}`}
      icon="trash"
      confirmLabel="Delete profile"
      onConfirm={() =>
        onRemove(choice === DELETE ? { delete_accounts: true } : { transfer_accounts_to: target })
      }
      onCancel={onCancel}
    >
      <p>
        {profile.name} has {one ? '1 account' : `${count} accounts`}. Choose what happens to{' '}
        {one ? 'it' : 'them'}.
      </p>
      <fieldset className="choice-cards">
        <legend className="visually-hidden">Accounts</legend>
        {admin && (
          <Choice
            value={TRANSFER}
            picked={choice}
            onPick={setChoice}
            title={`Transfer ${them}`}
            note="Statements and transactions move too."
          >
            <SelectField
              label="Transfer to"
              value={target}
              onChange={setTarget}
              options={others.map((other) => ({ value: other.id, label: other.name }))}
            />
          </Choice>
        )}
        <Choice
          value={DELETE}
          picked={choice}
          onPick={setChoice}
          title={`Delete ${them}`}
          note="Statements and transactions are removed too. This can't be undone."
        />
      </fieldset>
    </ConfirmDialog>
  );
}
