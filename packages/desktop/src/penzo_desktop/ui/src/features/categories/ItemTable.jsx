import EmptyText from './EmptyText.jsx';
import ItemActions from './ItemActions.jsx';

/** Merchants or rules as rows. `cells` returns the text of one row, the first naming it. */
export default function ItemTable({ label, headings, items, cells, actions, empty }) {
  if (!items.length) return <EmptyText>{empty}</EmptyText>;
  return (
    <table className="accounts-table" aria-label={label}>
      <thead>
        <tr>
          {[...headings, 'Actions'].map((heading) => (
            <th key={heading} scope="col">
              {heading}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {items.map((item) => {
          const [name, ...rest] = cells(item);
          return (
            <tr key={item.id}>
              <th scope="row">{name}</th>
              {rest.map((text, index) => (
                <td key={headings[index + 1]}>{text}</td>
              ))}
              <td>
                <ItemActions name={name} actions={actions(item)} />
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
