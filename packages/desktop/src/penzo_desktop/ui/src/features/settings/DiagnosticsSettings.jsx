import { useState } from 'react';
import { getDiagnostics } from '../../api/diagnostics/index.js';
import { useAction } from '../../hooks/useAction.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import CopyValue from '../../shared/components/CopyValue/CopyValue.jsx';
import { saveFile } from '../../shared/saveFile.js';

const save = (text) => {
  const bytes = new TextEncoder().encode(text);
  saveFile({
    file_name: 'penzo-diagnostics.txt',
    media_type: 'text/plain',
    data: btoa(String.fromCharCode(...bytes)),
  });
};

/** A report to send when something goes wrong. */
export default function DiagnosticsSettings() {
  const [report, setReport] = useState('');
  const { run, error, busy } = useAction();
  const check = () => run(async () => setReport((await getDiagnostics()).text));

  return (
    <section className="plain" aria-label="Diagnostics">
      <div className="card">
        <CardHeading
          icon="clipboard-pulse"
          title="Diagnostics"
          help="Versions and health checks to send with a problem report. No money or personal details."
        />
        <div className="request-actions">
          <button type="button" onClick={check} disabled={busy}>
            {busy ? 'Working…' : 'Run diagnostics'}
          </button>
          {report && (
            <button type="button" onClick={() => save(report)}>
              Save as file
            </button>
          )}
        </div>
        {report && (
          <div className="diagnostics-report">
            <CopyValue key={report} value={report} noun="report" />
          </div>
        )}
        {error && <p role="alert">{error}</p>}
      </div>
    </section>
  );
}
