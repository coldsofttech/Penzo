import ListSelect from '../../../shared/components/ListSelect/ListSelect.jsx';
import { accountOption } from '../accountOption.js';
import { useOwnedAccounts } from '../accounts/useBalances.js';
import Choice from '../Choice.jsx';
import { ScopeChoice } from '../settingsFields.jsx';
import WidgetSettings from '../WidgetSettings.jsx';

/** Which account's transactions to list, or all of them. */
function AccountField({ everyone, value, onChange }) {
  const { data } = useOwnedAccounts(everyone);
  const options = (data ?? []).filter((each) => !each.closed_at).map(accountOption);
  return (
    <ListSelect
      label="Account"
      value={value}
      options={[{ value: '', label: 'All accounts', icon: 'wallet2' }, ...options]}
      onChoose={onChange}
      searchable
    />
  );
}

/** What the recent transactions widget can be set to. */
export default function RecentSettings({ settings, admin, onChange, onClose }) {
  return (
    <WidgetSettings name="Recent transactions" {...{ settings, onChange, onClose }}>
      {(draft, set) => (
        <>
          <div className="setting-pair">
            <Choice
              label="How many"
              options={[
                [5, '5'],
                [10, '10'],
              ]}
              value={draft.count}
              onChange={set('count')}
            />
            {admin && (
              <ScopeChoice
                label="Whose transactions"
                value={draft.scope}
                onChange={(scope) => {
                  set('scope')(scope);
                  // The account chosen may not be among the others.
                  set('account')('');
                }}
              />
            )}
          </div>
          <AccountField
            everyone={admin && draft.scope === 'family'}
            value={draft.account}
            onChange={set('account')}
          />
        </>
      )}
    </WidgetSettings>
  );
}
