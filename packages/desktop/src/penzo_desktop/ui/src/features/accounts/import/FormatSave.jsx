import Icon from '../../../shared/components/Icon/Icon.jsx';
import ListSelect from '../../../shared/components/ListSelect/ListSelect.jsx';
import { kindIcon } from '../../../shared/institutionIcons.js';
import { ACCOUNT_TYPES, TYPE_ICONS } from '../types.js';

const TYPES = [
  { value: '', label: 'Any account type', icon: 'collection' },
  ...ACCOUNT_TYPES.map((type) => ({ ...type, icon: TYPE_ICONS.get(type.value) })),
];

/** Whether to keep the columns as a format, under what name and for which accounts. */
export default function FormatSave({ account, institutions, value, onChange }) {
  const set = (name, next) => onChange({ ...value, [name]: next });
  const kinds = new Map(institutions.map((each) => [each.name, each.kind]));
  // The account's bank, and the one already chosen, may not be in the list.
  const banks = new Set([...kinds.keys(), account.institution, value.institution].filter(Boolean));
  // The same test the lookup makes: a format for another bank or type is never used here.
  const unused =
    (value.institution && value.institution.toLowerCase() !== account.institution?.toLowerCase()) ||
    (value.account_type && value.account_type !== account.type);
  return (
    <div className={`import-keep${value.saving ? ' is-on' : ''}`}>
      <label className="import-switch">
        <span className="import-map-icon">
          <Icon name="bookmark-star" />
        </span>
        <span className="import-switch-text">
          <strong>Save as a statement format</strong>
          <small>Fills in these columns for you next time.</small>
        </span>
        <input
          type="checkbox"
          role="switch"
          aria-label="Save as a statement format"
          checked={value.saving}
          onChange={(event) => set('saving', event.target.checked)}
        />
      </label>
      {value.saving && (
        <div className="import-fields">
          <p className="field">
            <label htmlFor="format-name">Format name</label>
            <input
              id="format-name"
              value={value.name}
              maxLength={60}
              required
              onChange={(event) => set('name', event.target.value)}
            />
          </p>
          <ListSelect
            label="Banks & companies"
            searchable
            value={value.institution ?? ''}
            options={[
              { value: '', label: 'Any bank', icon: 'globe2' },
              ...[...banks]
                .sort()
                .map((name) => ({ value: name, label: name, icon: kindIcon(kinds.get(name)) })),
            ]}
            onChoose={(next) => set('institution', next || null)}
          />
          <ListSelect
            label="Account types"
            searchable
            value={value.account_type ?? ''}
            options={TYPES}
            onChoose={(next) => set('account_type', next || null)}
          />
          {unused && (
            <p className="notice" role="status">
              This format won&apos;t apply to the account you&apos;re importing into.
            </p>
          )}
        </div>
      )}
    </div>
  );
}
