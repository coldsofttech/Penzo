import { useState } from 'react';
import { checkRecoveryKey, newRecoveryKey } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import RecoveryKey from '../../shared/components/RecoveryKey/RecoveryKey.jsx';
import RecoveryKeyField from '../../shared/components/RecoveryKeyField/RecoveryKeyField.jsx';

/** Check the saved recovery key, or replace it. */
export default function RecoverySettings({ familyName }) {
  const [key, setKey] = useState('');
  const [result, setResult] = useState('');
  const [password, setPassword] = useState('');
  const [fresh, setFresh] = useState('');
  const check = useAction();
  const replace = useAction();

  if (fresh) {
    return (
      <RecoveryKey familyName={familyName} recoveryKey={fresh} onConfirmed={() => setFresh('')} />
    );
  }

  return (
    <>
      <Form
        title="Check my recovery key"
        action={check}
        submitLabel="Check"
        onSubmit={async () => {
          setResult('');
          const valid = await checkRecoveryKey(familyName, key);
          setResult(valid ? 'This key works.' : 'This key does not work.');
        }}
      >
        <RecoveryKeyField label="Recovery key" value={key} onChange={setKey} required />
        {result && <p role="status">{result}</p>}
      </Form>
      <Form
        title="Replace the recovery key"
        action={replace}
        submitLabel="Make a new key"
        onSubmit={async () => {
          setFresh(await newRecoveryKey(password));
          setPassword('');
        }}
      >
        <p>The old key stops working.</p>
        <Field
          label="Family password"
          type="password"
          value={password}
          onChange={setPassword}
          autoComplete="current-password"
          required
        />
      </Form>
    </>
  );
}
