import { useState } from 'react';
import { exportFamily } from '../../api/exports/index.js';
import { useAction } from '../../hooks/useAction.js';
import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import { saveFile } from '../../shared/saveFile.js';
import SuccessBanner from '../../shared/components/SuccessBanner/SuccessBanner.jsx';

const INCLUDED = [
  ['Family settings', 'name, tax region, currency and start days'],
  ['Profiles', 'everyone in the family, including archived ones'],
  ['Accounts', 'every account, including closed ones'],
  ['Transactions', 'from all accounts and profiles'],
  ['Your own lists', 'banks and companies, merchants and categories that you added'],
];

const FORMATS = [
  ['csv', 'CSV', 'filetype-csv'],
  ['json', 'JSON', 'filetype-json'],
];

/** The admin's full copy of everything the family entered. */
export default function ExportSettings() {
  // The format picked, while the warning is showing.
  const [asking, setAsking] = useState('');
  const [message, setMessage] = useState('');
  const { run, error, busy, clear } = useAction();

  const make = () => {
    const format = asking;
    setAsking('');
    setMessage('');
    run(async () => {
      saveFile(await exportFamily(format));
      setMessage('Export ready.');
    });
  };

  return (
    <section aria-label="Export">
      <CardHeading
        icon="download"
        title="Export"
        help="Keep your own copy of your family's data."
      />
      <div className="setting-rows">
        <div className="field">
          <span>Download everything as a zip file</span>
          <ActionsMenu
            label="Export family data"
            text="Export family data"
            icon="download"
            disabled={busy}
            actions={FORMATS.map(([format, name, icon]) => ({
              label: name,
              icon,
              run: () => setAsking(format),
            }))}
          />
        </div>
      </div>
      <div className="export-details">
        <p>
          Penzo puts your data into one zip file on this computer. Choose CSV files, which open in a
          spreadsheet such as Excel, or JSON files, which other programs can read.
        </p>
        <h3>Export includes</h3>
        <ul>
          {INCLUDED.map(([name, detail]) => (
            <li key={name}>
              <strong>{name}</strong>: {detail}
            </li>
          ))}
        </ul>
        <p>
          Not included: passwords and sign-in details, deleted items, and the banks, merchants and
          categories that come with Penzo.
        </p>
      </div>
      <SuccessBanner message={message} onClose={() => setMessage('')} />
      <ErrorBanner message={error} onClose={clear} />
      {asking && (
        <ConfirmDialog
          title="Export family data"
          icon="download"
          tone="accent"
          confirmLabel="Export"
          onConfirm={make}
          onCancel={() => setAsking('')}
        >
          <p>
            The file is not encrypted. Anyone who opens it can read your accounts and transactions,
            so keep it somewhere safe.
          </p>
        </ConfirmDialog>
      )}
    </section>
  );
}
