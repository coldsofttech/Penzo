import { useState } from 'react';
import { getMoney } from '../../../api/transactions/index.js';
import AddonSlot from '../../../shared/components/AddonSlot/AddonSlot.jsx';
import EmptyState from '../../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../../shared/components/Skeleton/Skeleton.jsx';
import { monthStartDay, periodFilters, periodLabel } from '../../transactions/periods.js';
import { useMoney } from '../useMoney.js';
import { usePro } from '../usePro.js';
import { useCategoryIcons } from '../useSpending.js';
import Widget from '../Widget.jsx';
import MoneyFigures from './MoneyFigures.jsx';
import { summarise } from './moneyFlow.js';
import MoneyRows from './MoneyRows.jsx';
import MoneySettings, { PRO_SHOWS } from './MoneySettings.jsx';
import { useMoneyFlow } from './useMoneyFlow.js';

/**
 * Money in and out over the period, as figures or its largest parts. An add-on can draw them in
 * the "money-figures" slot, with what it has of its own such as the monthly trend.
 */
export default function MoneyWidget({ title, period: pagePeriod, settings, admin, onChange }) {
  const format = useMoney();
  const pro = usePro();
  const icons = useCategoryIcons();
  const [editing, setEditing] = useState(false);
  const period = settings.period || pagePeriod;
  const family = admin && settings.scope === 'family';
  const locked = PRO_SHOWS.includes(settings.show);
  // Without Pro, a breakdown saved while the plan had it shows the totals.
  const show = locked && !pro ? 'total' : settings.show;
  // The totals need no breakdown, and the trend is one by month.
  const by = show === 'total' ? undefined : show.replace('trend', 'month');
  const { rows, error } = useMoneyFlow(period, family, by, !locked || pro !== null);

  const { view } = settings;
  const summary = rows && summarise(rows, { ...settings, show });
  let body;
  if (error) body = <ErrorBanner message={error} />;
  else if (!summary) body = <Skeleton />;
  else if (!summary.groups.length) {
    body = <EmptyState icon="arrow-down-up">No money in or out in this period.</EmptyState>;
  } else {
    const { date_from, date_to } = periodFilters(period);
    const figures = summary.groups.map((group) => {
      const money = (minor) => format(minor, group.currency);
      return (
        <div key={group.currency} className="money-group">
          <MoneyFigures {...group} view={view} money={money} />
          {group.rows.length > 0 && (
            <MoneyRows rows={group.rows} {...{ show, view, icons, money }} />
          )}
        </div>
      );
    });
    // An add-on's screen can draw the same figures beside those of the period before.
    body = (
      <AddonSlot
        slot="money-figures"
        fallback={figures}
        props={{
          groups: summary.groups,
          icons: Object.fromEntries(icons),
          query: { date_from, date_to, everyone: family, by },
          view,
          show,
          load: getMoney,
          monthStartDay: monthStartDay(),
          format,
        }}
      />
    );
  }
  const when = periodLabel(period);

  return (
    <Widget
      icon="arrow-down-up"
      title={title}
      subtitle={[family && 'Family', when].filter(Boolean).join(' · ')}
      className={`money-widget size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      {body}
      {editing && (
        <MoneySettings
          {...{ settings, admin, pro, onChange }}
          currencies={summary?.currencies ?? []}
          onClose={() => setEditing(false)}
        />
      )}
    </Widget>
  );
}
