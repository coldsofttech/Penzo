import { categoryOptions } from '../../shared/categoryOptions.js';
import DateField from '../../shared/components/DateField/DateField.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import FilterMenu from '../../shared/components/FilterMenu/FilterMenu.jsx';
import { PERIOD_OPTIONS, periodFilters } from './periods.js';
import { NO_FILTERS } from './query.js';
import { shortcutProps } from '../../shared/shortcuts/shortcuts.js';

/** A search box, and a filter menu that also holds the date and amount ranges. */
export default function TransactionFilters({ filters, lookups, onChange, fixedAccount, children }) {
  const set = (name, value) => {
    if (name === 'period') return onChange({ ...filters, ...periodFilters(value) });
    // A date typed by hand is no longer the chosen period.
    const period = name.startsWith('date_') ? '' : filters.period;
    return onChange({ ...filters, period, [name]: value });
  };
  const groups = [
    [
      'account_id',
      'Account',
      'All accounts',
      lookups.accounts.map((each) => ({ value: each.id, label: each.name })),
    ],
    ['category_id', 'Category', 'All categories', categoryOptions(lookups.categories)],
    [
      'merchant',
      'Merchant',
      'All merchants',
      lookups.merchants.map((name) => ({ value: name, label: name })),
    ],
    [
      'direction',
      'Money in or out',
      'Both',
      [
        { value: 'in', label: 'Money in' },
        { value: 'out', label: 'Money out' },
      ],
    ],
    [
      'missing',
      'Missing details',
      'Any',
      [
        { value: 'uncategorised', label: 'Uncategorised' },
        { value: 'no_merchant', label: 'No merchant' },
      ],
    ],
    ['period', 'Period', 'Any time', PERIOD_OPTIONS],
  ]
    // On an account's own page there is no other account to pick.
    .filter(([name]) => !(fixedAccount && name === 'account_id'))
    .map(([name, label, all, options]) => [name, label, [{ value: '', label: all }, ...options]]);
  const ranges = [
    ['date_from', 'From', DateField],
    ['date_to', 'To', DateField],
    ['min_amount', 'Smallest amount', Field, 'decimal'],
    ['max_amount', 'Largest amount', Field, 'decimal'],
  ];
  return (
    <div className="account-filters" role="search" aria-label="Filter transactions">
      <input
        type="search"
        {...shortcutProps('search')}
        aria-label="Search transactions"
        placeholder="Search transactions"
        maxLength={200}
        value={filters.search}
        onChange={(event) => set('search', event.target.value)}
      />
      <FilterMenu
        groups={groups}
        filters={filters}
        onChange={set}
        onClear={() => onChange({ ...NO_FILTERS, search: filters.search })}
        // A period counts once, not again for the two dates it fills.
        extraInUse={
          ranges.filter(
            ([name]) => !(filters.period && name.startsWith('date_')) && Reflect.get(filters, name),
          ).length
        }
        extra={ranges.map(([name, label, Control, inputMode]) => (
          <Control
            key={name}
            label={label}
            inputMode={inputMode}
            value={Reflect.get(filters, name)}
            onChange={(value) => set(name, value)}
          />
        ))}
      />
      {children}
    </div>
  );
}
