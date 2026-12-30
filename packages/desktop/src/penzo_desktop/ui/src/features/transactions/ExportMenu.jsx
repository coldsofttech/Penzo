import { runAddonAction } from '../../api/addons/index.js';
import { exportTransactionsCsv } from '../../api/exports/index.js';
import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import { saveFile } from '../../shared/saveFile.js';

// Excel and PDF come with the Exports add-on.
const PRO = [
  ['exports.excel', 'Export to Excel', 'file-earmark-spreadsheet'],
  ['exports.pdf', 'Export to PDF', 'file-earmark-pdf'],
];

/** The ways to save the transactions that match, as they are filtered and sorted now. */
export default function ExportMenu({ request, unlocked, run }) {
  const save = (make) => () => run(async () => saveFile(await make(request())));
  const actions = [
    { label: 'Export to CSV', icon: 'filetype-csv', run: save(exportTransactionsCsv) },
    ...PRO.filter(([name]) => unlocked(name)).map(([name, label, icon]) => ({
      label,
      icon,
      run: save((wanted) => runAddonAction(name, wanted)),
    })),
  ];
  return <ActionsMenu label="Export transactions" actions={actions} />;
}
