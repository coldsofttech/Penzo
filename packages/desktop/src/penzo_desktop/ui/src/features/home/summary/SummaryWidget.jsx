import { useContext, useState } from 'react';
import EmptyState from '../../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../../shared/components/Skeleton/Skeleton.jsx';
import { currenciesOf } from '../../../shared/currencyOrder.js';
import { periodLabel } from '../../transactions/periods.js';
import { HomeContext } from '../HomeContext.js';
import MoneyFigures from '../money/MoneyFigures.jsx';
import { summarise } from '../money/moneyFlow.js';
import { useMoneyFlow } from '../money/useMoneyFlow.js';
import SizeSettings from '../SizeSettings.jsx';
import SpendingList from '../SpendingList.jsx';
import { toSlices } from '../slices.js';
import { useMoney } from '../useMoney.js';
import { useCategoryIcons, useSpending } from '../useSpending.js';
import Widget from '../Widget.jsx';

const TOP = 3;
const ignore = () => {};

/** Income, spending, what is left and the top categories, together. */
export default function SummaryWidget({ period, settings, onChange }) {
  const { mainCurrency } = useContext(HomeContext);
  const format = useMoney();
  const icons = useCategoryIcons();
  const flow = useMoneyFlow(period, false, undefined, true);
  const spending = useSpending(period, undefined, false);
  const [editing, setEditing] = useState(false);

  const error = flow.error || spending.error;
  let body;
  if (error) body = <ErrorBanner message={error} />;
  else if (!flow.rows || !spending.rows) body = <Skeleton />;
  else if (!flow.rows.length) {
    body = <EmptyState icon="clipboard-data">No money in or out in this period.</EmptyState>;
  } else {
    const { groups } = summarise(flow.rows, { show: 'total', view: 'both' });
    body = currenciesOf(flow.rows, mainCurrency).map((currency) => {
      const money = (minor) => format(minor, currency);
      const group = groups.find((each) => each.currency === currency);
      const rows = spending.rows.filter((row) => row.currency === currency);
      return (
        <div key={currency} className="money-group">
          <MoneyFigures {...group} view="both" money={money} />
          <SpendingList
            slices={toSlices(rows, TOP).slices}
            {...{ icons, money }}
            active=""
            onActive={ignore}
          />
        </div>
      );
    });
  }

  return (
    <Widget
      icon="clipboard-data"
      title="Summary"
      subtitle={periodLabel(period)}
      className={`money-widget summary-widget size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      {body}
      {editing && (
        <SizeSettings
          title="Summary"
          {...{ settings, onChange }}
          onClose={() => setEditing(false)}
        />
      )}
    </Widget>
  );
}
