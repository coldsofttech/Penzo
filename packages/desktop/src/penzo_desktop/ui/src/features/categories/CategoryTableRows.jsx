import CategoryMenu from './CategoryMenu.jsx';
import CategoryToggle from './CategoryToggle.jsx';
import CategoryIcon from '../../shared/components/CategoryIcon/CategoryIcon.jsx';
import PrivateNote from '../../shared/components/PrivateNote/PrivateNote.jsx';
import { valuesOf } from './filters.js';
import { sortRows } from '../../shared/sortRows.js';

/** A category's table row and, when open, a row for each of its subcategories. */
export default function CategoryTableRows(props) {
  const { category, values, columns, sort, open, onToggle, ...on } = props;
  const cells = (row) =>
    columns.map(([column]) => <td key={column}>{Reflect.get(row, column)}</td>);
  const children = open
    ? sortRows(
        category.shown.map((child) => ({ child, values: valuesOf(child) })),
        sort,
      )
    : [];
  return (
    <>
      {/* A mouse shortcut: the name is the button that keyboard and screen reader users press. */}
      <tr
        onClick={(event) => {
          if (!event.target.closest('button, .menu')) onToggle();
        }}
      >
        <th scope="row">
          <CategoryToggle category={category} open={open} onToggle={onToggle}>
            <PrivateNote item={category} />
          </CategoryToggle>
        </th>
        {cells(values)}
        <td>
          <CategoryMenu category={category} {...on} />
        </td>
      </tr>
      {children.map(({ child, values: own }) => (
        <tr key={child.id} className="category-child">
          <th scope="row">
            <CategoryIcon name={child.icon} />
            {child.name} <PrivateNote item={child} />
          </th>
          {cells(own)}
          <td>
            <CategoryMenu category={child} {...on} />
          </td>
        </tr>
      ))}
    </>
  );
}
