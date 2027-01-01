import { useEffect, useState } from 'react';
import { listInstitutions } from '../../api/institutions/index.js';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import ImportPanel from '../accounts/import/ImportPanel.jsx';

const PAGE = { icon: 'receipt', title: 'Transactions - Import statement' };

/** The statement import as started from Transactions, which it returns to. */
export default function TransactionImport({ accounts, onDone }) {
  const [institutions, setInstitutions] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => {
    let current = true;
    listInstitutions().then(
      (found) => current && setInstitutions(found),
      (failed) => current && setError(failed.message),
    );
    return () => {
      current = false;
    };
  }, []);
  if (error) return <ErrorBanner message={error} />;
  if (!institutions) return <Skeleton />;
  // Already on Transactions, so asking to see them only closes the import.
  return (
    <ImportPanel
      {...{ accounts, institutions, onDone }}
      initial
      page={PAGE}
      onOpen={() => onDone()}
    />
  );
}
