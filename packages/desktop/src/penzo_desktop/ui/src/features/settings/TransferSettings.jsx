import { useState } from 'react';
import { getTransferSuggestions, setTransferDays } from '../../api/links/index.js';
import { useAction } from '../../hooks/useAction.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { useAnswer } from '../home/useAnswer.js';

const DAYS = Array.from({ length: 15 }, (_, day) => ({
  value: String(day),
  label: day === 1 ? '1 day' : `${day} days`,
}));

/** How far apart the two sides of a suggested transfer can be. Shown only with Pro. */
export default function TransferSettings() {
  const { data } = useAnswer('transfer-days', getTransferSuggestions);
  const [chosen, setChosen] = useState(null);
  const action = useAction();
  if (!data?.available) return null;
  return (
    <section className="card" aria-label="Transfer suggestions">
      <CardHeading
        icon="arrow-left-right"
        title="Transfer suggestions"
        help="Changes apply at once, to your profile only."
      />
      {action.error && <ErrorBanner message={action.error} />}
      <div className="setting-rows">
        <SelectField
          label="Days apart, at most"
          value={chosen ?? String(data.days)}
          options={DAYS}
          onChange={(value) =>
            action.run(async () => {
              await setTransferDays(Number(value));
              setChosen(value);
            })
          }
        />
      </div>
    </section>
  );
}
