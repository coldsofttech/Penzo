import { useContext, useRef, useState } from 'react';
import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import { pickCurrency } from '../../shared/money.js';
import { periodLabel } from '../transactions/periods.js';
import Donut from './Donut.jsx';
import { HomeContext } from './HomeContext.js';
import SpendingList from './SpendingList.jsx';
import SpendingSettings from './SpendingSettings.jsx';
import { toSlices } from './slices.js';
import { useMoney } from './useMoney.js';
import { useCategoryIcons, useSpending } from './useSpending.js';
import Widget from './Widget.jsx';

// What was filed on the category itself, not on one of its subcategories.
const unfiled = (parent) => (row) =>
  row.category_id === parent.id
    ? { ...row, category_id: null, category_name: 'No subcategory' }
    : row;

/** Money out in the period by category; choosing one shows its subcategories. */
export default function SpendingWidget({ period: pagePeriod, settings, admin, onChange }) {
  const { mainCurrency } = useContext(HomeContext);
  const format = useMoney();
  const period = settings.period || pagePeriod;
  const [parent, setParent] = useState(null);
  const { rows: found, error } = useSpending(
    period,
    parent?.id,
    admin && settings.scope === 'family',
  );
  const rows = parent ? found?.map(unfiled(parent)) : found;
  const [editing, setEditing] = useState(false);
  const [active, setActive] = useState('');
  const icons = useCategoryIcons();
  const currencies = [...new Set((rows ?? []).map((row) => row.currency))];
  const currency = pickCurrency(currencies, settings.currency, mainCurrency);
  const money = (minor) => format(minor, currency);

  // Fewer rows must not shorten the page, which would make it jump.
  const content = useRef(null);
  const [held, setHeld] = useState({ period, height: 0 });
  const show = (category) => {
    if (category) setHeld({ period, height: content.current.offsetHeight });
    setActive('');
    setParent(category);
  };
  const choose = (id) =>
    show({ id, name: rows.find((row) => row.category_id === id).category_name });
  const when = periodLabel(period);

  let body;
  if (error) body = <ErrorBanner message={error} />;
  else if (!rows) body = <Skeleton />;
  else if (!rows.length)
    body = <EmptyState icon="pie-chart">No spending in this period.</EmptyState>;
  else {
    const { slices, total } = toSlices(
      rows.filter((row) => row.currency === currency),
      settings.count,
    );
    const { parts } = settings;
    const onCategory = parent ? undefined : choose;
    body = (
      <div className={`spending only-${parts}`}>
        {parts !== 'details' && (
          <Donut
            {...{ slices, total, money, active, onCategory }}
            // Without the list, the slices are how a category is read and chosen.
            alone={parts === 'chart'}
            onActive={setActive}
          />
        )}
        {parts !== 'chart' && (
          <SpendingList {...{ slices, icons, money, active, onCategory }} onActive={setActive} />
        )}
      </div>
    );
  }

  const family = admin && settings.scope === 'family';
  const subtitle = [family && 'Family', parent?.name, when, currencies.length > 1 && currency];

  return (
    <Widget
      icon="pie-chart"
      title="Spending by category"
      subtitle={subtitle.filter(Boolean).join(' · ')}
      className={`size-${settings.size}`}
      onBack={parent ? () => show(null) : undefined}
      onSettings={() => setEditing(true)}
    >
      <div ref={content} style={{ minHeight: held.period === period ? held.height : 0 }}>
        {body}
      </div>
      {editing && (
        <SpendingSettings
          {...{ settings, currencies, admin, onChange }}
          onClose={() => setEditing(false)}
        />
      )}
    </Widget>
  );
}
