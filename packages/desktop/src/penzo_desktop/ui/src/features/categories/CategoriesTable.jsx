import SortHeader from '../../shared/components/SortHeader/SortHeader.jsx';
import CategoryTableRows from './CategoryTableRows.jsx';

/** The categories as a table that sorts by any column the profile chose to show. */
export default function CategoriesTable({ rows, columns, sort, onSort, accordion, ...on }) {
  return (
    <table className="accounts-table category-table" aria-label="Categories">
      <thead>
        <tr>
          {[['name', 'Name'], ...columns].map(([column, label]) => (
            <SortHeader key={column} column={column} label={label} sort={sort} onSort={onSort} />
          ))}
          <th scope="col">
            <span className="accounts-table-hidden">Actions</span>
          </th>
        </tr>
      </thead>
      <tbody>
        {rows.map(({ category, values }) => (
          <CategoryTableRows
            key={category.id}
            category={category}
            values={values}
            columns={columns}
            sort={sort}
            open={accordion.isOpen(category)}
            onToggle={() => accordion.toggle(category)}
            {...on}
          />
        ))}
      </tbody>
    </table>
  );
}
