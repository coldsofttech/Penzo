import { useState } from 'react';
import { newRecoveryKey } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import RecoveryKey from '../../shared/components/RecoveryKey/RecoveryKey.jsx';

/** Replace the recovery key, and show the new one to be saved. */
export default function ReplaceRecoveryKey({ familyName }) {
  const [password, setPassword] = useState('');
  const [fresh, setFresh] = useState('');
  const replace = useAction();

  if (fresh) {
    // The new key takes the whole row, so it is read without wrapping.
    return (
      <div className="recovery-fresh">
        <RecoveryKey familyName={familyName} recoveryKey={fresh} onConfirmed={() => setFresh('')} />
      </div>
    );
  }

  return (
    <Form
      title="Replace the recovery key"
      heading={
        <CardHeading
          icon="arrow-repeat"
          title="Replace the recovery key"
          help="The old key stops working."
        />
      }
      action={replace}
      submitLabel={
        <>
          <Icon name="arrow-repeat" /> Make a new key
        </>
      }
      onSubmit={async () => {
        setFresh(await newRecoveryKey(password));
        setPassword('');
      }}
    >
      <div className="account-builder account-builder--single">
        <Field
          label="Family password"
          type="password"
          value={password}
          onChange={setPassword}
          autoComplete="current-password"
          required
        />
      </div>
    </Form>
  );
}
