import { useState } from 'react';
import { runAddonAction } from '../../api/addons/index.js';
import AddonSlot from '../../shared/components/AddonSlot/AddonSlot.jsx';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import Tabs from '../../shared/components/Tabs/Tabs.jsx';
import AboutSettings from './AboutSettings.jsx';
import AccountsViewSettings from './AccountsViewSettings.jsx';
import CheckRecoveryKey from './CheckRecoveryKey.jsx';
import DeleteFamily from './DeleteFamily.jsx';
import DiagnosticsSettings from './DiagnosticsSettings.jsx';
import ExportSettings from './ExportSettings.jsx';
import FamilySettings from './FamilySettings.jsx';
import { HelpSettings } from './HelpSettings.jsx';
import LicenseSettings from './license/LicenseSettings.jsx';
import LogSettings from './LogSettings.jsx';
import { MissingMonthsSettings } from './MissingMonthsSettings.jsx';
import MoneyColourSettings from './MoneyColourSettings.jsx';
import TotalCardSettings from './TotalCardSettings.jsx';
import { DEFAULT_COLOURS } from '../../shared/moneyColours.js';
import ReplaceRecoveryKey from './ReplaceRecoveryKey.jsx';
import TransferSettings from './TransferSettings.jsx';
import UpdateSettings from './UpdateSettings.jsx';

const TABS = [
  ['family', 'Family'],
  ['display', 'Display'],
  ['license', 'License'],
  ['help', 'Help'],
  ['about', 'About'],
];
// The tabs holding only what the admin can do.
const ADMIN_TABS = new Set(['family', 'license']);
// The add-on has no sign-in of its own, so it is given the call to make.
const RATE_PROPS = { run: runAddonAction };

export default function SettingsScreen(props) {
  const {
    session,
    onSession,
    accountsView = 'rows',
    onAccountsView,
    pageSize = 10,
    onPageSize,
    moneyColours = DEFAULT_COLOURS,
    onMoneyColours,
    initialTab,
  } = props;
  const admin = session.is_admin;
  const tabs = admin ? TABS : TABS.filter(([id]) => !ADMIN_TABS.has(id));
  const [tab, setTab] = useState(initialTab ?? tabs[0][0]);
  // Panels are hidden, not removed, so switching tabs loses nothing typed or shown.
  const panel = (id) => ({ className: 'settings-panel', hidden: tab !== id });

  return (
    <>
      <PageHeader
        icon="gear"
        title="Settings"
        tabbed
        summary={admin ? 'Your family, display and app' : 'Your display and app'}
      />
      <Tabs tabs={tabs} tab={tab} onTab={setTab} />
      {admin && (
        <div {...panel('family')}>
          <FamilySettings
            taxRegion={session.tax_region}
            mainCurrency={session.main_currency}
            familyTransfers={session.family_transfers}
            monthStartDay={session.month_start_day}
            weekStartDay={session.week_start_day}
            onSession={onSession}
          />
          {/* Pro: how each pair of currencies gets its rate. */}
          <AddonSlot slot="currency-settings" props={RATE_PROPS} />
          <div className="tiles recovery-tiles">
            <CheckRecoveryKey familyName={session.family.name} />
            <ReplaceRecoveryKey familyName={session.family.name} />
          </div>
          <ExportSettings />
          {tab === 'family' && <LogSettings />}
          <DeleteFamily familyName={session.family.name} />
        </div>
      )}
      <div {...panel('display')}>
        <AccountsViewSettings
          view={accountsView}
          onView={onAccountsView}
          pageSize={pageSize}
          onPageSize={onPageSize}
        />
        <MoneyColourSettings colours={moneyColours} onColours={onMoneyColours} />
        <TotalCardSettings />
        <TransferSettings />
        <MissingMonthsSettings />
      </div>
      {admin && (
        <div {...panel('license')}>
          <LicenseSettings />
        </div>
      )}
      <div {...panel('about')}>
        {/* Read afresh each visit, so a newly activated license shows. */}
        {tab === 'about' && <AboutSettings />}
        {tab === 'about' && admin && <UpdateSettings />}
        <DiagnosticsSettings />
      </div>
      <div {...panel('help')}>{tab === 'help' && <HelpSettings />}</div>
    </>
  );
}
