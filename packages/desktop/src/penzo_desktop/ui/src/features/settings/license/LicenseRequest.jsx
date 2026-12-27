import { useState } from 'react';
import CopyValue from '../../../shared/components/CopyValue/CopyValue.jsx';
import CardHeading from '../../../shared/components/CardHeading/CardHeading.jsx';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import { requestLicense } from '../../../api/license/index.js';
import { useAction } from '../../../hooks/useAction.js';

/** Prepares the email that asks for a trial or Pro licence. Nothing is sent by the app. */
export default function LicenseRequest() {
  const [request, setRequest] = useState(null);
  const { run, error, busy } = useAction();
  const ask = (type) => run(async () => setRequest(await requestLicense(type)));

  return (
    <div className="card">
      <CardHeading
        icon="envelope"
        title="Request a license"
        help="Licenses are issued for this device on request."
      />
      <div className="request-actions">
        <button type="button" disabled={busy} onClick={() => ask('trial')}>
          <Icon name="hourglass-split" /> Request a trial
        </button>
        <button type="button" className="button-primary" disabled={busy} onClick={() => ask('pro')}>
          <Icon name="star-fill" /> Request Pro
        </button>
      </div>
      {request && (
        <dl className="license-draft">
          {[
            ['To', 'email address', request.email],
            ['Subject', 'subject', request.subject],
            ['Message', 'message', request.message],
          ].map(([term, noun, value]) => (
            <div key={term}>
              <dt>{term}</dt>
              <dd>
                <CopyValue key={value} value={value} noun={noun} />
              </dd>
            </div>
          ))}
        </dl>
      )}
      {error && <p role="alert">{error}</p>}
    </div>
  );
}
