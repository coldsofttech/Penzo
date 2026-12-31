import { useState } from 'react';
import { missingMonthsMode } from '../../api/accounts/index.js';
import { useAction } from '../../hooks/useAction.js';
import { useAddonActions } from '../../hooks/useAddonActions.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { useAnswer } from '../home/useAnswer.js';

const MODES = [
  { value: 'off', label: 'Off' },
  { value: 'warn', label: 'Warn' },
  { value: 'track', label: 'Track' },
];
const load = () => missingMonthsMode();

function ModeCard() {
  const { data } = useAnswer('missing-months-mode', load);
  const [chosen, setChosen] = useState(null);
  const action = useAction();
  if (!data) return null;
  return (
    <section className="card" aria-label="Missing statement months">
      <CardHeading
        icon="calendar-x"
        title="Missing statement months"
        help="Warn lists them. Track also lets you mark a month as nothing to import. Your profile only."
      />
      {action.error && <ErrorBanner message={action.error} />}
      <div className="setting-rows">
        <SelectField
          label="On an account's page"
          value={chosen ?? data.mode}
          options={MODES}
          onChange={(mode) =>
            action.run(async () => {
              await missingMonthsMode(mode);
              setChosen(mode);
            })
          }
        />
      </div>
    </section>
  );
}

/** Shown only with Pro. */
export function MissingMonthsSettings() {
  const unlocked = useAddonActions();
  return unlocked('statements.missing-months-mode') ? <ModeCard /> : null;
}
