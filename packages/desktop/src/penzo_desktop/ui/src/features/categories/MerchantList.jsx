import ColumnPicker from '../../shared/components/ColumnPicker/ColumnPicker.jsx';
import NoMatches from '../../shared/components/NoMatches/NoMatches.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import { useMerchantColumns } from '../../hooks/useMerchantColumns.js';
import { paginate } from '../../shared/paginate.js';
import { sortRows } from '../../shared/sortRows.js';
import MerchantCards from './MerchantCards.jsx';
import MerchantFilters from './MerchantFilters.jsx';
import MerchantsTable from './MerchantsTable.jsx';
import { COLUMNS, filterMerchants, merchantRows, NO_MERCHANT_FILTERS } from './merchantList.js';

/** Every merchant as cards or rows, searched, filtered and paged. */
export default function MerchantList({
  merchants,
  categories,
  types,
  view,
  profile,
  state,
  ...on
}) {
  const { sort, sortBy, filters, setFilters, paging } = state;
  const [chosen, choose] = useMerchantColumns(profile);
  const columns = COLUMNS.filter(([column]) => chosen.includes(column));
  // A hidden column cannot be what the table is sorted by.
  const visible = sort.column === 'name' || chosen.includes(sort.column);
  const order = visible ? sort : { column: 'name', descending: false };
  const rows = filterMerchants(merchantRows(merchants, categories, types), filters);
  const page = paginate(sortRows(rows, order), paging);
  const asRows = view === 'rows';

  return (
    <>
      <div className="accounts-toolbar">
        <MerchantFilters {...{ categories, types, filters }} onChange={setFilters} />
        {asRows && <ColumnPicker columns={COLUMNS} shown={chosen} onChange={choose} />}
      </div>
      {asRows && rows.length > 0 && (
        <MerchantsTable rows={page.shown} columns={columns} sort={order} onSort={sortBy} {...on} />
      )}
      {!asRows && <MerchantCards rows={page.shown} {...on} />}
      <Pager total={rows.length} view={page} paging={paging} />
      {!rows.length && (
        <NoMatches
          title="No merchants match these filters."
          hint="Try another search, or clear the filters."
          clearLabel="Show all"
          onClear={() => setFilters(NO_MERCHANT_FILTERS)}
        />
      )}
    </>
  );
}
