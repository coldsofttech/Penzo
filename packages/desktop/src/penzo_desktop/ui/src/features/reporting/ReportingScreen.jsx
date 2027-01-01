import { useState } from 'react';
import { useAddon } from '../../shared/components/AddonSlot/useAddon.js';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import ScopeToggle from '../../shared/components/ScopeToggle/ScopeToggle.jsx';
import SegmentedToggle from '../../shared/components/SegmentedToggle/SegmentedToggle.jsx';
import Tabs from '../../shared/components/Tabs/Tabs.jsx';
import { useMoney } from '../home/useMoney.js';
import { customPeriod, periodLabel } from '../transactions/periods.js';
import ExpandAll from './ExpandAll.jsx';
import PeriodPicker from './PeriodPicker.jsx';
import ProReport from './ProReport.jsx';
import RegularReport from './RegularReport.jsx';
import ReportOverview from './ReportOverview.jsx';
import { currentChoice, reportRange } from './reportRange.js';
import { useOpenedDays } from './useOpenedDays.js';
import { useReport } from './useReport.js';

const TABS = [
  ['overview', 'Overview'],
  ['calendar', 'Calendar'],
  ['charts', 'Charts'],
  ['regular', 'Regular payments'],
];
const BREAKDOWNS = [
  ['category', 'Category'],
  ['merchant', 'Merchant'],
];
const PRO_BREAKDOWNS = [...BREAKDOWNS, ['account', 'Accounts']];
const CALENDAR_VIEWS = ['week', 'month', 'year'];

/** Reports on a chosen period: figures and what was spent where, and with Pro a calendar and charts. */
export default function ReportingScreen({ admin, mainCurrency, weekStartDay = 0 }) {
  const [tab, setTab] = useState('overview');
  const [view, setView] = useState('month');
  const [choice, setChoice] = useState(currentChoice);
  const [range, setRange] = useState(() => reportRange('month', currentChoice()));
  const [scope, setScope] = useState('own');
  const [by, setBy] = useState('category');
  const format = useMoney();
  const pro = Boolean(useAddon('reporting-calendar'));
  // Only the admin may see every profile's money.
  const everyone = admin && scope === 'all';
  // The calendar has no day or custom range.
  const only = tab === 'calendar' ? CALENDAR_VIEWS : undefined;
  const shownView = only && !only.includes(view) ? 'month' : view;
  const chosen = reportRange(shownView, choice);
  // A date still being typed keeps the last complete range.
  const complete = Boolean(chosen.date_from && chosen.date_to);
  if (complete && (chosen.date_from !== range.date_from || chosen.date_to !== range.date_to)) {
    setRange(chosen);
  }
  const shown = complete ? chosen : range;
  const period = customPeriod(shown);
  const extra = { ...shown, everyone, mainCurrency, format };
  const report = useReport(period, everyone, by);
  const week = useOpenedDays(shown.date_from, everyone);
  const expandable = tab === 'overview' && report.listed.length > 0;

  const header = (summary) => (
    <>
      <PageHeader icon="bar-chart" title="Reporting" summary={summary} />
      <Tabs tabs={TABS} tab={tab} onTab={setTab} />
    </>
  );
  // Regular payments are what is committed, so there is no period to choose.
  if (tab === 'regular') {
    return (
      <>
        {header('What your regular payments come to')}
        <RegularReport onClose={() => setTab('overview')} />
      </>
    );
  }

  return (
    <>
      {header(periodLabel(period))}
      <PeriodPicker
        {...{ choice, pro, only }}
        view={shownView}
        onView={setView}
        onChoice={setChoice}
        thisYear={currentChoice().year}
        actions={
          <>
            {(tab === 'overview' || pro) && (
              <SegmentedToggle
                label="Group by"
                options={pro ? PRO_BREAKDOWNS : BREAKDOWNS}
                value={by}
                onChange={setBy}
              />
            )}
            {expandable && <ExpandAll allOpen={report.allOpen} onToggle={report.toggleAll} />}
            {pro && tab === 'calendar' && shownView === 'week' && (
              <ExpandAll allOpen={week.allOpen} onToggle={week.toggleAll} />
            )}
          </>
        }
      >
        {admin && <ScopeToggle scope={scope} onScope={setScope} label="Whose money" />}
      </PeriodPicker>
      {tab === 'overview' ? (
        <ReportOverview {...{ report, by, period, everyone, mainCurrency, format }} />
      ) : (
        <ProReport
          key={tab}
          feature={tab}
          onClose={() => setTab('overview')}
          weekStartDay={weekStartDay}
          view={shownView}
          by={by}
          opened={week.opened}
          onToggle={week.toggle}
          onMonth={(key) => {
            setChoice({ ...choice, year: key.slice(0, 4), month: key.slice(5) });
            setView('month');
          }}
          {...extra}
        />
      )}
    </>
  );
}
