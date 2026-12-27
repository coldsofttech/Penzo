import { useEffect, useState } from 'react';
import { getLicense, removeLicense } from '../../../api/license/index.js';
import ConfirmDialog from '../../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import SuccessBanner from '../../../shared/components/SuccessBanner/SuccessBanner.jsx';
import { useAction } from '../../../hooks/useAction.js';
import LicenseForm from './LicenseForm.jsx';
import LicenseRequest from './LicenseRequest.jsx';
import LicenseStatus from './LicenseStatus.jsx';

/** The licence of this computer, which unlocks the installed add-ons. For the admin. */
export default function LicenseSettings() {
  const [license, setLicense] = useState(null);
  const [confirming, setConfirming] = useState(false);
  const [message, setMessage] = useState('');
  const { run, error } = useAction();

  useEffect(() => {
    run(async () => setLicense(await getLicense()));
  }, [run]);

  const installed = (next) => {
    setLicense(next);
    setMessage('License activated.');
  };
  const remove = () => {
    setConfirming(false);
    run(async () => {
      setLicense(await removeLicense());
      setMessage('License removed.');
    });
  };

  return (
    <section aria-label="License">
      <h2>License</h2>
      {license && !license.addons_installed && (
        <p>No add-ons are installed, so there is nothing to license.</p>
      )}
      {license?.addons_installed && (
        <>
          <LicenseStatus license={license} />
          <LicenseForm onInstalled={installed} />
          {license.type && (
            <button type="button" onClick={() => setConfirming(true)}>
              Remove license
            </button>
          )}
          <LicenseRequest />
        </>
      )}
      {confirming && (
        <ConfirmDialog
          title="Remove license"
          icon="trash"
          confirmLabel="Remove"
          onConfirm={remove}
          onCancel={() => setConfirming(false)}
        >
          <p>The add-ons it unlocks go back to the Free plan.</p>
        </ConfirmDialog>
      )}
      <SuccessBanner message={message} onClose={() => setMessage('')} />
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
