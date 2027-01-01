import PageHeader from '../../../shared/components/PageHeader/PageHeader.jsx';
import ImportFile from './ImportFile.jsx';
import QueueSummary from './QueueSummary.jsx';
import { ACCOUNTS_PAGE } from './importPage.js';
import { canImport } from './rows.js';
import { useFileQueue } from './useFileQueue.js';

/** Importing statements into `accounts`, one file after another, on their own page. */
export default function ImportPanel(props) {
  const { accounts: all, institutions = [], initial, onDone, onOpen } = props;
  const { page = ACCOUNTS_PAGE } = props;
  const accounts = all.filter(canImport);
  const queue = useFileQueue();
  const { files, results, index } = queue;

  if (files.length > 1 && index === files.length) {
    return (
      <>
        <PageHeader {...page} />
        <div className="account-panel import-panel">
          <QueueSummary results={results} onDone={onDone} />
        </div>
      </>
    );
  }
  // Each file is read only after the one before it is saved, so repeats across them are flagged.
  return (
    <ImportFile key={index} {...{ accounts, institutions, initial, queue, page, onDone, onOpen }} />
  );
}
