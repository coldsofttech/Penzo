import Icon from '../../shared/components/Icon/Icon.jsx';

/** A column header that sorts the table when clicked. */
export default function SortHeader({ column, label, sort, onSort }) {
  const active = sort.column === column;
  const order = sort.descending ? 'descending' : 'ascending';
  return (
    <th scope="col" aria-sort={active ? order : undefined}>
      <button type="button" onClick={() => onSort(column)}>
        {label}
        {active && <Icon name={sort.descending ? 'caret-down-fill' : 'caret-up-fill'} />}
      </button>
    </th>
  );
}
