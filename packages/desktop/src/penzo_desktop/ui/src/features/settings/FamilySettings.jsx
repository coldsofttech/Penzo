import { useState } from 'react';
import { getSession, makePrimary, setFamilyTaxRegion } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import { TAX_REGIONS } from '../../shared/regions.js';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import SuccessBanner from '../../shared/components/SuccessBanner/SuccessBanner.jsx';

export default function FamilySettings({ taxRegion, onSession }) {
  const [message, setMessage] = useState('');
  const { run, error } = useAction();

  const perform = (work, text) =>
    run(async () => {
      setMessage('');
      await work();
      setMessage(text);
    });

  return (
    <section aria-label="Family">
      <h2>Family</h2>
      <SelectField
        label="Main tax region"
        value={taxRegion}
        options={TAX_REGIONS}
        onChange={(region) =>
          perform(async () => {
            await setFamilyTaxRegion(region);
            onSession(await getSession());
          }, 'Saved.')
        }
      />
      <button
        type="button"
        onClick={() =>
          perform(async () => {
            await makePrimary();
            onSession(await getSession());
          }, 'This is now the primary family.')
        }
      >
        Make this the primary family
      </button>
      <SuccessBanner message={message} onClose={() => setMessage('')} />
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
