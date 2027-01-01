import { useState } from 'react';
import { exportFamily } from '../../api/exports/index.js';
import { useAction } from '../../hooks/useAction.js';
import { useAddonActions } from '../../hooks/useAddonActions.js';
import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import { useAddon } from '../../shared/components/AddonSlot/useAddon.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import { useExports } from '../../shared/exports.js';

/** What the zip holds, naming the Pro lists only to those who have them. */
const included = ({ rules, regular }) => [
  ['Family settings', 'name, tax region, currency and start days'],
  ['Profiles', 'everyone in the family, including archived ones'],
  ['Accounts', 'every account, including closed ones'],
  ['Transactions', 'from all accounts and profiles'],
  [
    'Your own lists',
    rules
      ? 'banks and companies, merchants, categories and rules that you added'
      : 'banks and companies, merchants and categories that you added',
  ],
  ...(regular ? [['Regular payments and income', 'the ones you saved']] : []),
  ['Original statements', 'the files you imported, and a list of what each one belongs to'],
];

const FORMATS = [
  ['csv', 'CSV', 'filetype-csv'],
  ['json', 'JSON', 'filetype-json'],
];

/** The admin's full copy of everything the family entered. */
export default function ExportSettings() {
  // The format picked, while the warning is showing.
  const [asking, setAsking] = useState('');
  const exports = useExports();
  const { run, error, busy, clear } = useAction();
  const rules = Boolean(useAddon('category-rules'));
  const regular = useAddonActions()('regular-payments.save');

  const make = () => {
    const format = asking;
    setAsking('');
    run(() => exports.start('family', { file_format: format }, () => exportFamily(format)));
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
            disabled={busy || exports.busy}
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
          spreadsheet such as Excel, or JSON files.
        </p>
        <h3>Export includes</h3>
        <ul>
          {included({ rules, regular }).map(([name, detail]) => (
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
            The file is not encrypted. Anyone who opens it can read your accounts, transactions and
            bank statements, so keep it somewhere safe.
          </p>
        </ConfirmDialog>
      )}
    </section>
  );
}
