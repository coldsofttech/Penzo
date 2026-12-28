import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import BalanceWidget from './BalanceWidget.jsx';
import MoneyWidget from './money/MoneyWidget.jsx';
import SpendingWidget from './SpendingWidget.jsx';

/** What a widget shows. Recent activity is not built yet. */
export default function HomeWidget({ widget, period, admin, settings, onChange }) {
  const { type, title, icon } = widget;
  if (type === 'money') {
    return <MoneyWidget {...{ title, period, admin, settings, onChange }} />;
  }
  if (type === 'spending') {
    return <SpendingWidget {...{ period, admin, settings, onChange }} />;
  }
  if (type === 'balance') {
    return <BalanceWidget {...{ admin, settings, onChange }} />;
  }
  return (
    <section className="card" aria-label={title}>
      <h2>{title}</h2>
      <EmptyState icon={icon}>No transactions yet.</EmptyState>
    </section>
  );
}
