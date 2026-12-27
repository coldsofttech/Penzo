import ColumnPicker from '../../shared/components/ColumnPicker/ColumnPicker.jsx';
import NoMatches from '../../shared/components/NoMatches/NoMatches.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import { useCategoryColumns } from '../../hooks/useCategoryColumns.js';
import { paginate } from '../../shared/paginate.js';
import { sortRows } from '../../shared/sortRows.js';
import CategoriesTable from './CategoriesTable.jsx';
import CategoryCard from './CategoryCard.jsx';
import CategoryFilters from './CategoryFilters.jsx';
import { COLUMNS } from './columns.js';
import { filterCategories, NO_FILTERS, valuesOf } from './filters.js';
import { grouped } from './options.js';
import { useAccordion } from './useAccordion.js';

/** Every category as cards or rows, each opening to its subcategories. */
export default function CategoryList({ categories, view, profile, state, ...on }) {
  const { sort, sortBy, filters, setFilters, paging } = state;
  const [chosen, choose] = useCategoryColumns(profile);
  const accordion = useAccordion(filters.search);
  const columns = COLUMNS.filter(([column]) => chosen.includes(column));
  // A hidden column cannot be what the table is sorted by.
  const visible = sort.column === 'name' || chosen.includes(sort.column);
  const order = visible ? sort : { column: 'name', descending: false };
  const matches = filterCategories(grouped(categories), filters);
  const rows = matches.map((category) => ({ category, values: valuesOf(category) }));
  const asRows = view === 'rows';
  const page = paginate(asRows ? sortRows(rows, order) : rows, paging);
  const onPage = page.shown.map(({ category }) => category);
  const allOpen = onPage.every((each) => !each.shown.length || accordion.isOpen(each));

  return (
    <>
      <div className="accounts-toolbar">
        <CategoryFilters filters={filters} onChange={setFilters} />
        {onPage.length > 0 && (
          <button type="button" onClick={() => accordion.set(onPage, !allOpen)}>
            {allOpen ? 'Collapse all' : 'Expand all'}
          </button>
        )}
        {asRows && <ColumnPicker columns={COLUMNS} shown={chosen} onChange={choose} />}
      </div>
      {asRows && rows.length > 0 && (
        <CategoriesTable
          rows={page.shown}
          columns={columns}
          sort={order}
          onSort={sortBy}
          accordion={accordion}
          {...on}
        />
      )}
      {!asRows && (
        <ul className="category-cards">
          {onPage.map((category) => (
            <CategoryCard
              key={category.id}
              category={category}
              open={accordion.isOpen(category)}
              onToggle={() => accordion.toggle(category)}
              {...on}
            />
          ))}
        </ul>
      )}
      <Pager total={rows.length} view={page} paging={paging} />
      {!rows.length && (
        <NoMatches
          title="No categories match these filters."
          hint="Try another search, or clear the filters."
          clearLabel="Show all"
          onClear={() => setFilters(NO_FILTERS)}
        />
      )}
    </>
  );
}
