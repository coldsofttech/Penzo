import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import { currenciesOf } from '../../shared/currencyOrder.js';
import MoneyFigures from '../home/money/MoneyFigures.jsx';
import { summarise } from '../home/money/moneyFlow.js';
import { useCategoryIcons } from '../home/useSpending.js';
import CategoryTable from './CategoryTable.jsx';

/** Money in, out and left over the period, and what was spent where. */
export default function ReportOverview({ report, by, period, everyone, mainCurrency, format }) {
  const icons = useCategoryIcons();
  const { flow, spending, opened, toggle } = report;

  const error = flow.error || spending.error;
  if (error) return <ErrorBanner message={error} />;
  if (!flow.rows || !spending.rows) return <Skeleton />;
  if (!flow.rows.length) {
    return <EmptyState icon="bar-chart">No money in or out in this period.</EmptyState>;
  }
  const { groups } = summarise(flow.rows, { show: 'total', view: 'both' });
  return currenciesOf(flow.rows, mainCurrency).map((currency) => {
    const money = (minor) => format(minor, currency);
    const rows = spending.rows.filter((row) => row.currency === currency);
    return (
      <section key={currency} className="card report" aria-label={currency}>
        <MoneyFigures
          {...groups.find((group) => group.currency === currency)}
          view="both"
          money={money}
        />
        {rows.length > 0 && (
          <CategoryTable
            {...{ rows, by, icons, currency, period, everyone, money, opened }}
            onToggle={toggle}
          />
        )}
      </section>
    );
  });
}
