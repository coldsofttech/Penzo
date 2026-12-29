import { useState } from 'react';
import { listCurrencies } from '../../api/accounts/index.js';
import {
  getSession,
  makePrimary,
  setFamilyMainCurrency,
  setFamilyTaxRegion,
  setFamilyTransfers,
} from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';
import { TAX_REGIONS } from '../../shared/regions.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import SegmentedToggle from '../../shared/components/SegmentedToggle/SegmentedToggle.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import SuccessBanner from '../../shared/components/SuccessBanner/SuccessBanner.jsx';
import { useAnswer } from '../home/useAnswer.js';

const ON_OFF = [
  ['on', 'On'],
  ['off', 'Off'],
];

export default function FamilySettings(props) {
  const { taxRegion, mainCurrency, familyTransfers, onSession } = props;
  const currencies = useAnswer('currencies', listCurrencies);
  const [message, setMessage] = useState('');
  const { run, error } = useAction();

  const perform = (work, text) =>
    run(async () => {
      setMessage('');
      await work();
      setMessage(text);
    });

  const chooseTransfers = (choice) => {
    const enabled = choice === 'on';
    if (enabled === familyTransfers) return;
    perform(async () => {
      await setFamilyTransfers(enabled);
      onSession(await getSession());
    }, 'Saved.');
  };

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
        <SelectField
          label="Main currency"
          value={mainCurrency}
          options={(currencies.data ?? [mainCurrency]).map((code) => ({
            value: code,
            label: code,
          }))}
          onChange={(currency) =>
            perform(async () => {
              await setFamilyMainCurrency(currency);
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
        <div className="field">
          <span>Enable transfers between family accounts</span>
          <SegmentedToggle
            label="Transfers between family accounts"
            options={ON_OFF}
            value={familyTransfers ? 'on' : 'off'}
            onChange={chooseTransfers}
          />
        </div>
      </div>
      <SuccessBanner message={message} onClose={() => setMessage('')} />
      {(error || currencies.error) && <p role="alert">{error || currencies.error}</p>}
    </section>
  );
}
