import { useContext, useState } from 'react';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import { shownMonths } from '../../../shared/missingMonths.js';
import { HomeContext } from '../HomeContext.js';
import SizeSettings from '../SizeSettings.jsx';
import { useAccounts } from '../useAccounts.js';
import Widget from '../Widget.jsx';
import WidgetBody from '../WidgetBody.jsx';
import MissingRows from './MissingRows.jsx';
import { useMissingAccounts } from './useMissingAccounts.js';

const TITLE = 'Missing Statements';

/** Pro: the accounts with months no statement covers. Choosing one opens Accounts. */
export default function MissingWidget({ settings, onChange }) {
  const { onOpen } = useContext(HomeContext);
  const { accounts, error: unread } = useAccounts(false);
  const { report, error, dismiss, close } = useMissingAccounts();
  const [editing, setEditing] = useState(false);

  const names = new Map((accounts ?? []).map((account) => [account.id, account.name]));
  const listed = (report?.accounts ?? [])
    .map((each) => ({
      ...each,
      name: names.get(each.account_id),
      months: shownMonths(report.mode, each.missing, each.closed),
    }))
    .filter((each) => each.months.length && each.name);
  const off = report?.mode === 'off';

  let body;
  if (settings.size === 'square' && listed.length) {
    body = (
      <button type="button" className="notice-count" onClick={() => onOpen('accounts')}>
        <strong>{listed.length}</strong> with gaps
      </button>
    );
  } else {
    body = (
      <MissingRows
        {...{ listed }}
        tracking={report?.mode === 'track'}
        onOpen={() => onOpen('accounts')}
        onDismiss={dismiss}
        onClose={close}
      />
    );
  }

  return (
    <Widget
      icon="calendar-x"
      title={TITLE}
      className={`sized-list size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      {error && report && <ErrorBanner message={error} />}
      <WidgetBody
        error={unread || (!report && error)}
        loading={!report || !accounts}
        empty={!listed.length}
        icon={off ? 'calendar-x' : 'check-circle'}
        none={off ? 'Turned off in Settings.' : 'No missing statements.'}
      >
        {body}
      </WidgetBody>
      {editing && (
        <SizeSettings title={TITLE} {...{ settings, onChange }} onClose={() => setEditing(false)} />
      )}
    </Widget>
  );
}
