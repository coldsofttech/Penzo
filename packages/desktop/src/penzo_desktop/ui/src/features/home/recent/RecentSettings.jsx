import SelectField from '../../../shared/components/SelectField/SelectField.jsx';
import { useOwnedAccounts } from '../accounts/useBalances.js';
import Choice from '../Choice.jsx';
import { ScopeChoice } from '../settingsFields.jsx';
import WidgetSettings from '../WidgetSettings.jsx';

/** Which account's transactions to list, or all of them. */
function AccountField({ everyone, value, onChange }) {
  const { data } = useOwnedAccounts(everyone);
  const options = (data ?? [])
    .filter((each) => !each.closed_at)
    .map(({ id, name, owner }) => ({ value: id, label: owner ? `${name} (${owner})` : name }));
  return (
    <SelectField
      label="Account"
      value={value}
      options={[{ value: '', label: 'All accounts' }, ...options]}
      onChange={onChange}
    />
  );
}

/** What the recent transactions widget can be set to. */
export default function RecentSettings({ settings, admin, onChange, onClose }) {
  return (
    <WidgetSettings name="Recent transactions" {...{ settings, onChange, onClose }}>
      {(draft, set) => (
        <>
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
