import { useContext, useRef, useState } from 'react';
import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import { formatAmount } from '../../shared/money.js';
import { RevealContext } from '../../shared/privacy.js';
import { PERIOD_OPTIONS } from '../transactions/periods.js';
import Donut from './Donut.jsx';
import SpendingList from './SpendingList.jsx';
import SpendingSettings from './SpendingSettings.jsx';
import { toSlices } from './slices.js';
import { useCategoryIcons, useSpending } from './useSpending.js';
import Widget from './Widget.jsx';

const HIDDEN = '••••';

// What was filed on the category itself, not on one of its subcategories.
const unfiled = (parent) => (row) =>
  row.category_id === parent.id
    ? { ...row, category_id: null, category_name: 'No subcategory' }
    : row;

/** Money out in the period by category; choosing one shows its subcategories. */
export default function SpendingWidget({ period: pagePeriod, settings, admin, onChange }) {
  const revealed = useContext(RevealContext);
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
  const currency = currencies.includes(settings.currency) ? settings.currency : currencies[0];
  const money = (minor) => (revealed ? formatAmount(minor, currency) : HIDDEN);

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
  const when = PERIOD_OPTIONS.find((each) => each.value === period)?.label;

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
    body = (
      <div className="spending">
        <Donut {...{ slices, total, money, active }} onActive={setActive} />
        <SpendingList
          {...{ slices, icons, money, active }}
          onCategory={parent ? undefined : choose}
          onActive={setActive}
        />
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
      actions={
        <button
          type="button"
          className="widget-menu"
          aria-label="Widget settings"
          onClick={() => setEditing(true)}
        >
          <Icon name="three-dots-vertical" />
        </button>
      }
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
