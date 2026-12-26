import { useState } from 'react';
import { checkRecoveryKey } from '../../api/families.js';
import { useAction } from '../../shared/useAction.js';
import Field from '../../shared/components/Field.jsx';
import Form from '../../shared/components/Form.jsx';

/** Show a new recovery key once, and go on only after it has been typed back. */
export default function RecoveryKey({ familyName, recoveryKey, onConfirmed }) {
  const [typed, setTyped] = useState('');
  const action = useAction();

  const confirm = async () => {
    if (!(await checkRecoveryKey(familyName, typed))) {
      throw new Error('That does not match the recovery key.');
    }
    onConfirmed();
  };

  return (
    <Form title="Save your recovery key" action={action} submitLabel="Continue" onSubmit={confirm}>
      <p>
        Write this down or print it, and keep it somewhere safe. It is shown only now. If you lose
        both your password and this key, your data cannot be recovered by anyone.
      </p>
      <p>
        <code className="recovery-key">{recoveryKey}</code>
      </p>
      <Field label="Type the recovery key" value={typed} onChange={setTyped} required />
    </Form>
  );
}
