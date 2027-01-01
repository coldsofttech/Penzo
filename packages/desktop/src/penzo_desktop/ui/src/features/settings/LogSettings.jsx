import { useState } from 'react';
import { getLogSettings, setLogSettings } from '../../api/logs/index.js';
import { useAction } from '../../hooks/useAction.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { useAnswer } from '../home/useAnswer.js';

const MODES = [
  { value: 'off', label: 'Off' },
  { value: 'errors', label: 'Errors only' },
  { value: 'normal', label: 'Normal' },
  { value: 'debug', label: 'Debug' },
];

// The numbers offered, with the saved one if it was set to something else elsewhere.
const choices = (offered, saved, unit) =>
  [...new Set([...offered, saved])]
    .sort((a, b) => a - b)
    .map((value) => ({
      value: String(value),
      label: `${value} ${value === 1 || unit === 'MB' ? unit : `${unit}s`}`,
    }));

/** How much this installation logs, and how long the files are kept. For admins. */
export default function LogSettings() {
  const { data } = useAnswer('log-settings', getLogSettings);
  const [chosen, setChosen] = useState(null);
  const action = useAction();
  const settings = chosen ?? data;
  if (!settings) return null;
  const change = (changes) =>
    action.run(async () => setChosen(await setLogSettings({ ...settings, ...changes })));
  return (
    <section className="card" aria-label="Logs">
      <CardHeading
        icon="journal-text"
        title="Logs"
        help="For finding problems, kept on this computer only. No money or personal details. Changes apply to every family here."
      />
      {action.error && <ErrorBanner message={action.error} />}
      <div className="setting-rows">
        <SelectField
          label="Log mode"
          value={settings.mode}
          options={MODES}
          onChange={(mode) => change({ mode })}
        />
        <SelectField
          label="Keep logs for"
          value={String(settings.keep_days)}
          options={choices([7, 14, 30, 90], settings.keep_days, 'day')}
          onChange={(value) => change({ keep_days: Number(value) })}
        />
        <SelectField
          label="Space for logs, at most"
          value={String(settings.max_mb)}
          options={choices([10, 50, 100, 500], settings.max_mb, 'MB')}
          onChange={(value) => change({ max_mb: Number(value) })}
        />
      </div>
    </section>
  );
}
