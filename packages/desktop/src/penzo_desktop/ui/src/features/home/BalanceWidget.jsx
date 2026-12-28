import { useRef, useState } from 'react';
import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import BalanceRows from './BalanceRows.jsx';
import { summarise } from './balances.js';
import BalanceSettings from './BalanceSettings.jsx';
import { useAccounts } from './useAccounts.js';
import { useMoney } from './useMoney.js';
import Widget from './Widget.jsx';

/** What the accounts hold, a total for each currency; a group opens its accounts. */
export default function BalanceWidget({ settings, admin, onChange }) {
  const format = useMoney();
  const family = admin && settings.scope === 'family';
  const { accounts, error } = useAccounts(family);
  const [group, setGroup] = useState(null);
  const [editing, setEditing] = useState(false);
  // Fewer rows must not shorten the page, which would make it jump.
  const content = useRef(null);
  const [held, setHeld] = useState(0);
  const open = (row) => {
    setHeld(content.current.offsetHeight);
    setGroup(row);
  };

  const summary = accounts && summarise(accounts, settings, group?.group);
  let body;
  if (error) body = <ErrorBanner message={error} />;
  else if (!summary) body = <Skeleton />;
  else if (!summary.groups.length) {
    body = <EmptyState icon="wallet2">No account has a balance yet.</EmptyState>;
  } else {
    body = summary.groups.map(({ currency, total, rows }) => (
      <div key={currency} className="balance">
        <p className="balance-total">
          <small className="muted">{currency}</small>
          <strong>{format(total, currency)}</strong>
        </p>
        {rows.length > 0 && (
          <BalanceRows rows={rows} money={(minor) => format(minor, currency)} onOpen={open} />
        )}
      </div>
    ));
  }
  const subtitle = [family ? 'Family' : 'All accounts', group?.name];

  return (
    <Widget
      icon="wallet2"
      title="Total balance"
      subtitle={subtitle.filter(Boolean).join(' · ')}
      className={`size-${settings.size}`}
      onBack={group ? () => setGroup(null) : undefined}
      onSettings={() => setEditing(true)}
    >
      <div ref={content} style={{ minHeight: held }}>
        {body}
      </div>
      {summary?.missing > 0 && (
        <p className="muted balance-note">
          Not included, with no opening balance: {summary.missing}
        </p>
      )}
      {editing && (
        <BalanceSettings
          {...{ settings, admin }}
          onChange={(changes) => {
            setGroup(null);
            onChange(changes);
          }}
          onClose={() => setEditing(false)}
        />
      )}
    </Widget>
  );
}
