import { useContext, useState } from 'react';
import { getMoney, getSpending } from '../../api/transactions/index.js';
import AddonSlot from '../../shared/components/AddonSlot/AddonSlot.jsx';
import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import { periodFilters, periodLabel } from '../transactions/periods.js';
import { HomeContext } from './HomeContext.js';
import ChartSettings from './ChartSettings.jsx';
import { useMoney } from './useMoney.js';
import { useCategoryIcons } from './useSpending.js';
import Widget from './Widget.jsx';

const TITLE = 'Spending chart';
const load = { spending: getSpending, money: getMoney };

/** Spending as a donut, pie or bar chart, drawn by the Reporting add-on. */
export default function ChartWidget({ period, settings, onChange }) {
  const { mainCurrency } = useContext(HomeContext);
  const format = useMoney();
  const [editing, setEditing] = useState(false);
  const { date_from, date_to } = periodFilters(period);
  const { kind, by, currency, details } = settings;
  const icons = useCategoryIcons();
  // What the chart has open, with the way back to where it was.
  const [drill, setDrill] = useState(null);
  const chart = { kind, by, currency, details, icons, onDrill: setDrill };

  return (
    <Widget
      icon="bar-chart"
      title={TITLE}
      subtitle={[drill?.name, periodLabel(period)].filter(Boolean).join(' · ')}
      onBack={drill?.back}
      className={`chart-widget size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      <AddonSlot
        slot="reporting-widget"
        props={{ date_from, date_to, everyone: false, mainCurrency, format, load, chart }}
        fallback={<EmptyState icon="bar-chart">Charts need Pro.</EmptyState>}
      />
      {editing && (
        <ChartSettings
          title={TITLE}
          range={{ date_from, date_to }}
          {...{ settings, onChange }}
          onClose={() => setEditing(false)}
        />
      )}
    </Widget>
  );
}
