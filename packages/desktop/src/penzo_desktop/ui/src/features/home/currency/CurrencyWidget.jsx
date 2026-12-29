import { useContext, useState } from 'react';
import { runAddonAction } from '../../../api/addons/index.js';
import AddonSlot from '../../../shared/components/AddonSlot/AddonSlot.jsx';
import EmptyState from '../../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../../shared/components/Skeleton/Skeleton.jsx';
import { balanceItems } from '../../../shared/currencies.js';
import { formatAmount } from '../../../shared/money.js';
import { RevealContext } from '../../../shared/privacy.js';
import { periodFilters, periodLabel } from '../../transactions/periods.js';
import { useTrends } from '../accounts/useBalances.js';
import { HomeContext } from '../HomeContext.js';
import { useAccounts } from '../useAccounts.js';
import Widget from '../Widget.jsx';
import CurrencySettings from './CurrencySettings.jsx';

/**
 * A widget that an add-on draws in one chosen currency: the currency overview, or net worth with
 * the balances over the period.
 */
export default function CurrencyWidget(props) {
  const { type, title, period: pagePeriod, settings, admin, onChange } = props;
  const { mainCurrency } = useContext(HomeContext);
  const revealed = useContext(RevealContext);
  const [editing, setEditing] = useState(false);
  const worth = type === 'net_worth';
  const period = settings.period || pagePeriod;
  const family = admin && settings.scope === 'family';
  const { accounts, error } = useAccounts(family);
  const trends = useTrends(worth, period, family);
  const target = settings.currency || mainCurrency;
  const open = (accounts ?? []).filter((each) => !each.closed_at);
  const items = balanceItems(open);
  const { date_from, date_to } = periodFilters(period);
  const failed = error || trends.error;

  let body;
  if (failed) body = <ErrorBanner message={failed} />;
  else if (!accounts || (worth && !trends.data)) body = <Skeleton />;
  else {
    const asked = worth
      ? {
          series: open
            .filter((each) => trends.data.has(each.id))
            .map((each) => ({ currency: each.currency, points: trends.data.get(each.id) })),
        }
      : { totals: { everyone: family, filters: { date_from, date_to } } };
    body = (
      <AddonSlot
        slot={worth ? 'net-worth' : 'currency-overview'}
        fallback={<EmptyState icon="currency-exchange">This widget needs Pro.</EmptyState>}
        props={{
          ...asked,
          target,
          items,
          hidden: !revealed,
          run: runAddonAction,
          format: formatAmount,
        }}
      />
    );
  }

  return (
    <Widget
      icon={worth ? 'graph-up-arrow' : 'currency-exchange'}
      title={title}
      subtitle={[target, family && 'Family', periodLabel(period)].filter(Boolean).join(' · ')}
      className={`size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      {body}
      {editing && (
        <CurrencySettings
          {...{ title, settings, admin, onChange }}
          main={mainCurrency}
          codes={items.map((each) => each.currency)}
          onClose={() => setEditing(false)}
        />
      )}
    </Widget>
  );
}
