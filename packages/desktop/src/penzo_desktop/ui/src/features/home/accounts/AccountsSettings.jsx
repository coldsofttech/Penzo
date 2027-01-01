import SelectField from '../../../shared/components/SelectField/SelectField.jsx';
import ProChoice from '../ProChoice.jsx';
import { ScopeChoice } from '../settingsFields.jsx';
import WidgetSettings from '../WidgetSettings.jsx';
import AccountPicks from '../AccountPicks.jsx';
import { useOwnedAccounts } from './useBalances.js';

const ORDERS = [
  { value: 'balance', label: 'Largest balance first' },
  { value: 'name', label: 'Name' },
];

// Follows the scope chosen in the dialog, which may not be saved yet.
function OwnedPicks({ everyone, ...picks }) {
  const { data, error } = useOwnedAccounts(everyone);
  return <AccountPicks accounts={data} error={error} {...picks} />;
}

/** What the account balances widget can be set to. */
export default function AccountsSettings({ settings, admin, pro, onChange, onClose }) {
  return (
    <WidgetSettings name="Account balances" {...{ settings, onChange, onClose }}>
      {(draft, set) => (
        <>
          <SelectField
            label="Order by"
            value={draft.sort}
            options={ORDERS}
            onChange={set('sort')}
          />
          <ProChoice
            label="Balance trend"
            free={{ label: 'Balances only', icon: 'wallet2' }}
            paid={{ label: 'Trend over the period', icon: 'graph-up' }}
            pro={pro}
            checked={draft.trend}
            refusal="Balance trends need Pro."
            onChange={set('trend')}
          />
          <ProChoice
            label="Group accounts"
            free={{ label: 'No grouping', icon: 'list-ul' }}
            paid={{ label: 'By bank or company', icon: 'bank' }}
            pro={pro}
            checked={draft.grouped}
            refusal="Grouping by bank or company needs Pro."
            onChange={set('grouped')}
          />
          <div className="setting-pair">
            {admin && (
              <ScopeChoice label="Whose accounts" value={draft.scope} onChange={set('scope')} />
            )}
            <OwnedPicks
              everyone={admin && draft.scope === 'family'}
              excluded={draft.excluded}
              onChange={set('excluded')}
            />
          </div>
        </>
      )}
    </WidgetSettings>
  );
}
