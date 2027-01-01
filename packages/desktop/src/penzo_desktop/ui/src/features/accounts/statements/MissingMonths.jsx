import { useEffect, useState } from 'react';
import { dismissMonth, getMissingMonths } from '../../../api/accounts/index.js';
import { getClosedMonths, setClosedMonths } from '../../../api/core/index.js';
import { useAction } from '../../../hooks/useAction.js';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import { MissingBar } from './MissingBar.jsx';
import { shownMonths } from '../../../shared/missingMonths.js';

/**
 * Pro's notice of the months no statement covers. When the profile tracks them, `canChange`
 * lets each be marked as having nothing to import, and put back. Otherwise the notice can be
 * closed, and stays closed until another month goes missing.
 */
export function MissingMonths({ accountId, canChange }) {
  const [report, setReport] = useState(null);
  const [closed, setClosed] = useState([]);
  const action = useAction();
  const { run } = action;
  useEffect(() => {
    run(async () => {
      // Where nothing can be remembered, the notice just shows.
      const [found, saved] = await Promise.all([
        getMissingMonths(accountId),
        getClosedMonths(accountId).catch(() => []),
      ]);
      setClosed(saved ?? []);
      setReport(found);
    });
    // Read once for each account: `run` is new on every render.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [accountId]);

  const tracking = canChange && report?.mode === 'track';
  const mark = (month, dismissed) =>
    run(async () => setReport(await dismissMonth(accountId, month, dismissed)));
  const missing = report?.missing ?? [];
  const warning = report?.mode === 'warn';
  const close = () => {
    setClosed(missing);
    run(() => setClosedMonths(accountId, missing));
  };

  return (
    <>
      {action.error && <ErrorBanner message={action.error} onClose={action.clear} />}
      <MissingBar
        label="No transactions imported for:"
        months={shownMonths(report?.mode, missing, closed)}
        action={tracking ? 'Nothing to import' : undefined}
        onAction={(month) => mark(month, true)}
        onClose={warning ? close : undefined}
      />
      <MissingBar
        label="Marked as nothing to import:"
        months={report?.dismissed ?? []}
        action={tracking ? 'Put back' : undefined}
        onAction={(month) => mark(month, false)}
      />
    </>
  );
}
