import { useContext, useState } from 'react';
import { useAddon } from '../../../shared/components/AddonSlot/useAddon.js';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import RegularSlot from '../../../shared/components/RegularSlot/RegularSlot.jsx';
import { shownMonths } from '../../../shared/missingMonths.js';
import { HomeContext } from '../HomeContext.js';
import SizeSettings from '../SizeSettings.jsx';
import { useAccounts } from '../useAccounts.js';
import Widget from '../Widget.jsx';
import WidgetBody from '../WidgetBody.jsx';
import MissingRows from './MissingRows.jsx';
import { useMissingAccounts } from './useMissingAccounts.js';

const TITLE = 'Missing items';

/** Pro: months no statement covers, and regular payments that did not arrive. */
export default function MissingWidget({ settings, onChange }) {
  const { onOpen } = useContext(HomeContext);
  const { accounts, error: unread } = useAccounts(false);
  const { report, error, dismiss, close } = useMissingAccounts();
  const [editing, setEditing] = useState(false);
  const [missed, setMissed] = useState(0);
  const regular = useAddon('missed-payments');
  const [openRegular] = useState(() => () => onOpen('regular-payments'));

  const names = new Map((accounts ?? []).map((account) => [account.id, account.name]));
  const listed = (report?.accounts ?? [])
    .map((each) => ({
      ...each,
      name: names.get(each.account_id),
      months: shownMonths(report.mode, each.missing, each.closed),
    }))
    .filter((each) => each.months.length && each.name);
  const off = report?.mode === 'off';

  let body = null;
  if (settings.size === 'square' && listed.length) {
    body = (
      <button type="button" className="notice-count" onClick={() => onOpen('accounts')}>
        <strong>{listed.length}</strong> with gaps
      </button>
    );
  } else if (listed.length) {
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
        // Missed payments listed below are something missing too.
        empty={!listed.length && !missed}
        icon={off ? 'calendar-x' : 'check-circle'}
        none={
          off ? 'Turned off in Settings.' : regular ? 'Nothing missing.' : 'No missing statements.'
        }
      >
        {body}
      </WidgetBody>
      {regular && <RegularSlot slot="missed-payments" onOpen={openRegular} onCount={setMissed} />}
      {editing && (
        <SizeSettings title={TITLE} {...{ settings, onChange }} onClose={() => setEditing(false)} />
      )}
    </Widget>
  );
}
