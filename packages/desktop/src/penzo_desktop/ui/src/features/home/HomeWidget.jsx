import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import BalanceWidget from './BalanceWidget.jsx';
import SpendingWidget from './SpendingWidget.jsx';

/** What a widget shows. Those not yet built show no figures. */
export default function HomeWidget({ widget, period, admin, settings, onChange }) {
  const { id, title, icon } = widget;
  if (id === 'spending') {
    return <SpendingWidget {...{ period, admin, settings, onChange }} />;
  }
  if (id === 'balance') {
    return <BalanceWidget {...{ admin, settings, onChange }} />;
  }
  if (id === 'recent') {
    return (
      <section className="card" aria-label={title}>
        <h2>{title}</h2>
        <EmptyState icon={icon}>No transactions yet.</EmptyState>
      </section>
    );
  }
  return (
    <section className="card" aria-label={title}>
      <p className="muted">
        <Icon name={icon} /> {title}
      </p>
      <p className="figure">No data yet</p>
    </section>
  );
}
