import { useState } from 'react';
import { requestLicense } from '../../../api/license/index.js';
import { useAction } from '../../../hooks/useAction.js';

/** Prepares the email that asks for a trial or Pro licence. Nothing is sent by the app. */
export default function LicenseRequest() {
  const [request, setRequest] = useState(null);
  const { run, error, busy } = useAction();
  const ask = (type) => run(async () => setRequest(await requestLicense(type)));

  return (
    <div>
      <p>Licenses are issued for this device on request.</p>
      <button type="button" disabled={busy} onClick={() => ask('trial')}>
        Request a trial
      </button>
      <button type="button" disabled={busy} onClick={() => ask('pro')}>
        Request Pro
      </button>
      {request && (
        <div role="status">
          <p>
            Send this to <strong>{request.email}</strong>:
          </p>
          <pre>{`Subject: ${request.subject}\n\n${request.message}`}</pre>
        </div>
      )}
      {error && <p role="alert">{error}</p>}
    </div>
  );
}
