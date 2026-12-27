import { useState } from 'react';
import { checkRecoveryKey } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import RecoveryKeyField from '../../shared/components/RecoveryKeyField/RecoveryKeyField.jsx';
import SuccessBanner from '../../shared/components/SuccessBanner/SuccessBanner.jsx';

/** Check that the saved recovery key still works. */
export default function CheckRecoveryKey({ familyName }) {
  const [key, setKey] = useState('');
  const [works, setWorks] = useState(null);
  const check = useAction();

  return (
    <Form
      title="Check my recovery key"
      heading={
        <CardHeading
          icon="shield-check"
          title="Check my recovery key"
          help="Make sure the key you saved still works."
        />
      }
      action={check}
      submitLabel={
        <>
          <Icon name="check-lg" /> Check
        </>
      }
      onSubmit={async () => {
        setWorks(null);
        const valid = await checkRecoveryKey(familyName, key);
        setWorks(valid);
      }}
    >
      <div className="account-builder account-builder--single">
        <RecoveryKeyField label="Recovery key" value={key} onChange={setKey} required />
      </div>
      <SuccessBanner message={works && 'This key works.'} onClose={() => setWorks(null)} />
      <ErrorBanner
        message={works === false && 'This key does not work.'}
        onClose={() => setWorks(null)}
      />
    </Form>
  );
}
