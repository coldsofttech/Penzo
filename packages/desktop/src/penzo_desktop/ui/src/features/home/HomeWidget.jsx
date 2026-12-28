import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import BalanceWidget from './BalanceWidget.jsx';
import MoneyWidget from './money/MoneyWidget.jsx';
import NotificationsWidget from './notices/NotificationsWidget.jsx';
import SpendingWidget from './SpendingWidget.jsx';
import UsageWidget from './usage/UsageWidget.jsx';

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
  if (type === 'notifications') {
    return <NotificationsWidget {...{ admin, settings, onChange }} />;
  }
  if (type === 'usage') {
    return <UsageWidget {...{ settings, onChange }} />;
  }
  return (
    <section className="card" aria-label={title}>
      <h2>{title}</h2>
      <EmptyState icon={icon}>No transactions yet.</EmptyState>
    </section>
  );
}
