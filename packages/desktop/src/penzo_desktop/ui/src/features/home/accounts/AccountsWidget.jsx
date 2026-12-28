import { useContext, useState } from 'react';
import { periodLabel } from '../../transactions/periods.js';
import { HomeContext } from '../HomeContext.js';
import { useMoney } from '../useMoney.js';
import { usePro } from '../usePro.js';
import Widget from '../Widget.jsx';
import WidgetBody from '../WidgetBody.jsx';
import AccountLine from './AccountLine.jsx';
import { byBank, listed } from './accountList.js';
import AccountsSettings from './AccountsSettings.jsx';
import { useOwnedAccounts, useTrends } from './useBalances.js';

/** What each open account holds. With Pro, also how that moved, and by bank or company. */
export default function AccountsWidget({ period, settings, admin, onChange }) {
  const { onOpen } = useContext(HomeContext);
  const money = useMoney();
  const pro = usePro();
  const [editing, setEditing] = useState(false);
  const family = admin && settings.scope === 'family';
  // Saved Pro settings show the Free view without Pro.
  const trend = Boolean(pro) && settings.trend;
  const grouped = Boolean(pro) && settings.grouped;
  const { data, error } = useOwnedAccounts(family);
  const trends = useTrends(trend, period, family);
  const accounts = data && listed(data, settings);

  const rows = (shown) => (
    <ul className="widget-list">
      {shown.map((account) => (
        <AccountLine
          key={account.id}
          {...{ account, money }}
          points={trends.data?.get(account.id)}
          onOpen={() => onOpen('accounts', { accountId: account.id })}
        />
      ))}
    </ul>
  );
  const subtitle = [family ? 'Family' : 'All accounts', trend && periodLabel(period)];

  return (
    <Widget
      icon="bank"
      title="Account balances"
      subtitle={subtitle.filter(Boolean).join(' · ')}
      className={`sized-list size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      <WidgetBody
        error={error || trends.error}
        loading={!accounts}
        empty={accounts?.length === 0}
        icon="bank"
        none="No open accounts yet."
      >
        {grouped
          ? byBank(accounts ?? []).map((group) => (
              <section key={group.key} className="account-group">
                <h3>
                  <span>{group.name}</span>
                  <span>
                    {group.totals.map(([currency, minor]) => money(minor, currency)).join(' · ')}
                  </span>
                </h3>
                {rows(group.accounts)}
              </section>
            ))
          : rows(accounts ?? [])}
      </WidgetBody>
      {editing && (
        <AccountsSettings
          {...{ settings, admin, pro, onChange }}
          onClose={() => setEditing(false)}
        />
      )}
    </Widget>
  );
}
