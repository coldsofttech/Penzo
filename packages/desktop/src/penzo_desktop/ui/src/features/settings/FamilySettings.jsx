import { useState } from 'react';
import { getSession, makePrimary, setFamilyTaxRegion } from '../../api/families.js';
import { appInfo } from '../../api/core.js';
import { useAction } from '../../shared/useAction.js';
import { TAX_REGIONS } from '../../shared/regions.js';
import SelectField from '../../shared/components/SelectField.jsx';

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
      <button
        type="button"
        onClick={() =>
          run(async () => {
            const info = await appInfo();
            setMessage(`${info.name} ${info.version}`);
          })
        }
      >
        About this app
      </button>
      {message && <p role="status">{message}</p>}
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
