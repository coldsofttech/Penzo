import { useState } from 'react';
import { getSession, makePrimary, setFamilyTaxRegion } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import { TAX_REGIONS } from '../../shared/regions.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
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
      <CardHeading icon="people" title="Family" help="Changes apply to everyone in the family." />
      <div className="setting-rows">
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
        <p className="field">
          <span>Default family</span>
          <button
            type="button"
            onClick={() =>
              perform(async () => {
                await makePrimary();
                onSession(await getSession());
              }, 'This is now the default family.')
            }
          >
            Set as default
          </button>
        </p>
      </div>
      <SuccessBanner message={message} onClose={() => setMessage('')} />
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
